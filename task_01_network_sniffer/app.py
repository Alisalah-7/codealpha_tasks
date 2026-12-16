"""Local-only teaching dashboard and batch commands."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import logging
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from fixtures.generate import samples
from src.loop import exchange, HOST
from src.parse import parse
from src.stats import select, summarize, LABELS
from src.storage import config, export

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / 'build' / 'task01'


def analyze(preview):
    return [parse(item, preview) for item in samples()]


class Dashboard(BaseHTTPRequestHandler):
    def reply(self, text, mime='application/json', status=200, filename=None):
        data = text.encode()
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; style-src 'self' 'unsafe-inline'")
        if filename:
            self.send_header('Content-Disposition', 'attachment; filename=' + filename)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in ('/', '/style.css', '/desk.js'):
            name, mime = {'/': ('index.html', 'text/html'), '/style.css': ('style.css', 'text/css'),
                          '/desk.js': ('desk.js', 'text/javascript')}[url.path]
            return self.reply((HERE/'dashboard'/name).read_text(encoding='utf8'), mime)
        if url.path not in ('/records', '/export.csv', '/export.json'):
            return self.reply('Not found', 'text/plain', 404)
        try:
            label = parse_qs(url.query).get('label', ['All'])[0]
            rows = select(self.server.records, label)
            if url.path == '/records':
                return self.reply(json.dumps(dict(rows=rows, stats=summarize(rows))))
            fmt = url.path.split('.')[-1]
            self.reply(export(rows, fmt), 'text/csv' if fmt == 'csv' else 'application/json',
                       filename='synthetic-' + label + '.' + fmt)
        except ValueError as err:
            self.reply(str(err), 'text/plain', 400)

    def do_POST(self):
        if self.path != '/exchange' or self.headers.get('X-Lab') != 'local' or self.headers.get('Host') != f'{HOST}:{self.server.server_port}':
            return self.reply('Local action required', 'text/plain', 403)
        try:
            self.reply(json.dumps(exchange()))
        except (ValueError, OSError):
            logging.warning('UDP demonstration unavailable')
            self.reply('Loopback unavailable', 'text/plain', 503)

    def log_message(self, fmt, *args):
        logging.info('Local request %s', self.command)


def server(settings):
    rows = analyze(settings['preview'])
    http = HTTPServer((HOST, settings['port']), Dashboard)
    http.records = rows
    return http


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('action', choices=['fixtures', 'demo', 'loopback', 'dashboard'])
    cli.add_argument('--config', default=HERE/'config/default.json')
    cli.add_argument('--label', choices=['All', *LABELS], default='All')
    args = cli.parse_args()
    try:
        settings = config(args.config)
        OUTPUT.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(filename=OUTPUT/'activity.log', level=logging.INFO,
                            format='%(asctime)s %(levelname)s %(message)s')
        logging.info('Starting %s', args.action)
        if args.action == 'dashboard':
            with server(settings) as http:
                print(f'http://{HOST}:{http.server_port}', flush=True)
                http.serve_forever()
        elif args.action == 'loopback':
            print(json.dumps(exchange()))
        elif args.action == 'fixtures':
            (OUTPUT/'fixtures.json').write_text(json.dumps(list(samples()), indent=2))
            print('Wrote build/task01/fixtures.json')
        else:
            rows = select(analyze(settings['preview']), args.label)
            for fmt in ('csv', 'json'):
                (OUTPUT/('records.' + fmt)).write_text(export(rows, fmt), encoding='utf8', newline='')
            print(json.dumps(summarize(rows)))
    except KeyboardInterrupt:
        print('Dashboard stopped')
    except (OSError, ValueError) as err:
        cli.exit(1, f'Lab error: {err}\n')
    finally:
        logging.info('Stopped')


if __name__ == '__main__':
    main()
