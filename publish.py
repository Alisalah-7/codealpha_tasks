"""Rebuild the reviewed 17 December evidence register and report."""
from pathlib import Path
import os
import re
import sys
from urllib.parse import unquote
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit

base='https://github.com/Alisalah-7/codealpha_tasks/'
pdf=Path('report/CodeAlpha-Cybersecurity-Report.pdf')
items=[
('02/01-lesson.png','Recognition','Opening lesson','Sender and site guidance visible'),
('02/02-signs.png','Interaction','Destination selected','Explanation shown on mobile'),
('02/03-review.png','Feedback','Question nine','Incorrect answer explained'),
('02/04-results.png','Scoring','Practice summary','8/10 passed with two review topics'),
('02/05-mobile.png','Responsive layout','375 px lesson','No horizontal overflow'),
('04/01-dashboard.png','Visualization','Synthetic dashboard','3 alerts and 2 open tickets'),
('04/02-synthetic.txt','Local response','python task_04_network_ids/lab.py demo','Masked events and timestamped tickets'),
('04/03-tests.txt','Pipeline','python run.py test','10 passed including continuous input'),
('04/04-kali.txt','Kali validation','python3 run.py engine and bash task_04_network_ids/isolated.sh','Five replays and isolated live capture')]
items += [
('01/01-startup.png','Startup','Before analysis','Empty table and disabled exports'),
('01/02-overview.png','Dashboard','Analyze samples','Ten records, 484 IPv4 bytes'),
('01/03-packets.png','Packet records','Table and DNS detail','Addresses, ports and time shown'),
('01/04-distribution.png','Charts','All labels','Five labels and ten time points'),
('01/05-details.png','Layer sizes','HTTP request','20 + 20 + 43 = 83 bytes'),
('01/06-filter.png','Filter','HTTP selected','Two packets, 163 bytes'),
('01/07-loopback.png','UDP receipt','Send local message','19 application bytes received'),
('01/08-summary.png','Statistics','After reset','Mean size 48.4 bytes'),
('01/09-export.png','Download','JSON after CSV','Two filtered HTTP rows'),
('01/10-error.png','Recovery','Injected invalid response','Retry guidance and cleared data'),
('01/11-tests.txt','Python tests','python run.py task1-test','16 passed, no failures or skips'),
('01/12-mobile.png','Mobile layout','390 px browser','Table scroll stays inside the page')]
items += [
('03/01-workflow.txt','Loan workflow','python run.py task3-evidence','Ten observed CLI outcomes'),
('03/02-tests.txt','Loan tests','python run.py task3-test','19 passed including privacy and retry'),
('01/13-kali.txt','IPv4 capture','python3 run.py task1-isolated','One 47-byte packet matched UDP delivery'),
('03/03-kali.txt','POSIX storage','python3 run.py task3-test','19 passed as UID 65534'),
('03/04-windows.txt','Windows ACL','python task_03_secure_coding_review/check_acl.py','Temporary profile folder and file passed'),
('02/06-firefox.txt','Firefox 141','task1-ui and browser.py','Both browser suites passed on Windows')]
paths=['evidence/task_'+row[0] for row in items]
links=[base+'blob/main/'+p for p in paths]
refs=re.findall(r'\((https://[^)]+)\)',Path('docs/references.md').read_text(encoding='utf8'))

def report():
    md=['# Evidence register','', '16–17 December 2026, Baku time. E22–E23 use python run.py task3-evidence. E24–E25 contain selected Kali console lines. E26 covers a standard temporary profile. E27 uses CODEALPHA_BROWSER=firefox. Task 1 uses python run.py task1-evidence. Tasks 2 and 4 use python run.py evidence for PNGs. TXT files contain terminal output. E09 contains selected guest console lines. Test traffic was synthetic.','',
        '|ID|Task|Requirement|Source or state|Observed caption|File|','|---|---|---|---|---|---|']
    for i,(path,req,source,outcome) in enumerate(items):
        md.append(f'|E{i+1:02}|{path[:2]}|{req}|{source}|{outcome}|[{path[3:]}](task_{path})|')
    Path('evidence/README.md').write_text('\n'.join(md)+'\n',encoding='utf8',newline='\n')
    pdf.parent.mkdir(exist_ok=True)
    c=canvas.Canvas(str(pdf),pagesize=A4,invariant=1)
    c.setTitle('CodeAlpha | Defensive security lab')
    ink='#122841'
    teal='#04685F'
    def box(x,y,w,h,col):
        c.setFillColor(col)
        c.rect(x,y,w,h,fill=1,stroke=0)
    def label(x,y,s,size=11,color=ink,bold=False):
        c.setFillColor(color)
        c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
        c.drawString(x,y,s)
    def body(y,s):
        for line in simpleSplit(s,'Helvetica',12,478):
            label(54,y,line,12)
            y-=18
    def page(n,title):
        box(0,0,596,842,'#F5F8FB')
        box(0,722,596,120,ink)
        label(54,799,'CODEALPHA    /    CYBER SECURITY                                   17 DEC 2026',10,'#7CE9D0',True)
        label(54,752,title,27,'#FFFFFF',True)
        label(54,35,'DEFENSIVE SECURITY LAB      /      LOCAL REVIEW',9,teal,True)
        label(505,35,f'0{n} / 08',9)
    def title(y,s):
        label(54,y,s,16,teal,True)
    def flow(y,steps):
        for j,s in enumerate(steps):
            x=54+j*126
            box(x,y,110,42,'#D7EEE9')
            label(x+8,y+16,s,10,ink,True)
            if j<3:
                label(x+114,y+16,'>')
    page(1,'Four defensive security labs')
    title(670,'Executive summary')
    body(639,'From a single IPv4 packet to a network alert, these labs teach readers to inspect evidence before acting. The awareness lesson applies the same habit to unexpected messages.')
    body(566,'All 45 Python tests passed. Two browser suites exercised the dashboards and training course. A separate Kali session verified three Suricata rules.')
    for j,(name,steps) in enumerate([
        ('01   /   Packet analysis',['IPv4 samples','Parse','Filter','Export']),
        ('02   /   Phishing awareness',['Read cues','Inspect details','Decide','Review']),
        ('03   /   Secure coding review',['Validate','Apply policy','Commit','Verify']),
        ('04   /   Network monitoring',['EVE JSON','Validate','Store tickets','Display'])]):
        title(503-j*86,name)
        flow(449-j*86,steps)
    title(156,'Scope and method')
    body(126,'Windows ran Python 3.12.3, Edge 159 and Firefox 141. Packet Desk and Signal Desk each captured their own generated traffic on isolated Kali loopback interfaces. Loan Desk ran on both systems.')
    c.showPage()
    page(2,'01   /   Packet Desk')
    title(668,'Follow the bytes')
    body(635,'Ten synthetic IPv4 datagrams trace requests and replies between two documentation addresses. A Python parser checks lengths, decodes ports and renders a bounded preview. No network access is needed for analysis.')
    flow(533,['Generate','Decode','Count labels','CSV or JSON'])
    title(489,'Synthetic protocol distribution')
    body(460,'Each packet counts once. DNS travels over UDP and HTTP travels over TCP. The table preserves the underlying protocol for each record.')
    for j,(name,count) in enumerate([('TCP',3),('UDP',2),('ICMP',2),('DNS',1),('HTTP',2)]):
        y=394-29*j
        label(54,y,name,11,ink,True)
        box(122,y-3,308,14,'#DBE5F0')
        box(122,y-3,308*count/3,14,teal)
        label(450,y,f'{count}   /   {count*10}%',11)
    title(225,'484 bytes   /   48.4 bytes per packet')
    body(196,'Sixteen Python tests checked known packet sizes, invalid inputs, socket behavior and shutdown. Browser downloads contained both HTTP records, 83 and 80 bytes. See E10-E21 for the dashboard and tests.')
    body(114,'E24 captured one live IPv4 packet on isolated Kali loopback. Its 20-byte IP header and 8-byte UDP header enclosed the same 19 bytes delivered to the receiver. The 47 bytes stay outside the offline totals.')
    c.showPage()
    page(3,'02   /   Pause Point')
    title(668,'A decision before a click')
    body(637,'The learner compares a sender and a destination with an expected workplace domain. A legitimate in-app reminder provides a comparison. The course connects fear, urgency, authority and rewards to specific verification steps.')
    body(551,'Twilio described unauthorized access after employee deception. Cloudflare reported that physical keys helped prevent access. Together these cases illustrate the value of reporting and technical controls.')
    title(454,'Automated practice runs')
    body(425,'These are scripted choices, not learner performance data. The project sets an 80% practice threshold. Each question can earn one point.')
    for j,n in enumerate([0,7,8,10]):
        y=349-j*40
        label(54,y,str(n)+'/10',12)
        box(110,y-3,296,15,'#E0E7F2')
        box(110,y-3,n*29.6,15,teal if n>=8 else '#526AA3')
        label(430,y,'Passed' if n>=8 else 'Review',11)
    title(162,'Review checks')
    body(132,'Playwright checked disabled answers, repeated clicks, explanations, missed topics and reset. Desktop and mobile captures show the local module. Both Edge and Firefox passed on Windows.')
    c.showPage()
    page(4,'03   /   Loan Desk')
    title(670,'One item, one active loan')
    body(637,'A single operator manages three synthetic equipment IDs and two borrower codes. The review traced every command from the terminal to SQLite. The local OS account defines the trust boundary.')
    flow(531,['CLI input','Validate IDs','Check state','Write or reject'])
    title(483,'What changed after testing')
    body(451,'The first initialization test exposed a retry problem. Creating the final file before the schema was ready left an empty file after a simulated failure. The next initialization returned exit 1 instead of 0.')
    body(373,'The revised flow builds and checks a temporary database first. It publishes the complete file without overwriting an existing inventory. Retry and no-overwrite checks both passed.')
    title(286,'Privacy and storage   /   E22, E23, E25 and E26')
    body(254,'The detailed list includes borrower codes. For status summaries the new availability view hides them while preserving loan state. Ten CLI outcomes and 19 tests on each platform verified the changes.')
    title(168,'Limits and recommendations')
    body(136,'Kali refused shared storage. Windows ACL checks passed in an ordinary temporary profile. A separate sandbox had an extra grant. Check permissions for each profile and keep the register single-user.')
    c.showPage()
    page(5,'04   /   Signal Desk')
    title(664,'What the dashboard measures')
    body(633,'The sample generator supplies labeled JSON to the same reader used for EVE. It also writes five independent PCAP files for offline engine validation. No packets leave the machine.')
    for i,row in enumerate([('Fixture','Matched SID','Live ticket'),('Reserved DNS','1000001','None'),('Marked HTTP','1000002','Open'),('Restricted HTTP GET','1000003','Open'),('Ordinary DNS and HTTP','None each','None')]):
        y=535-34*i
        box(54,y,485,32,ink if not i else '#E4EDF5')
        for x,s in zip([63,254,383],row):
            label(x,y+11,s,11,'#FFFFFF' if not i else ink,not i)
    title(348,'Synthetic JSON and live results')
    body(318,'Ten tests covered file handling, identity, ticket creation and deterministic fixtures. A separate follower thread processed three successive writes. The dashboard displayed three synthetic alerts and two tickets.')
    title(229,'Limits and recommendations')
    body(199,'Both live runs processed 32 packets with zero drops in 28.940 and 21.581 seconds respectively. Loopback rejected offload changes. Only local traffic was tested.')
    body(135,'Kali 2026.3 ran Suricata 8.0.8 in a loopback-only namespace. Five PCAPs matched expectations. Live EVE recorded the same three IDs, two tickets and no malformed lines. See E09 for the sequence.')
    c.showPage()
    page(6,'Evidence   /   Tasks 2 and 4')
    title(676,'Evidence   /   Private repository')
    body(650,'Each row opens a file in the private GitHub repository. Readers need access to view these links.')
    for i,(_,req,source,outcome) in enumerate(items):
        if i==9:
            title(245,'Reading the evidence')
            body(212,'E01-E05 document the course. E06-E08 use synthetic JSON or local tests. E09 records a separate Kali engine run with generated traffic.')
            body(135,'The next page covers Task 1. Numbering preserves the identifiers already assigned to the training and monitoring evidence.')
            c.showPage()
            page(7,'Evidence   /   Task 1')
        if i==21:
            title(257,'Scope of the samples')
            body(225,'E10-E21 cover an offline dataset, local UDP delivery and browser behavior. E19 uses an intentionally invalid local response to demonstrate recovery.')
            body(149,'The displayed UDP receipt is separate from packet totals. See E24 on page 8 for the independent live interface check.')
            c.showPage()
            page(8,'Evidence   /   Tests and sources')
            title(677,'Loan Desk and cross-platform verification')
        y=584-35*i if i<9 else 660-30*(i-9) if i<21 else 623-32*(i-21)
        box(54,y,485,27,'#E0EFEE')
        label(62,y+13,f'E{i+1:02}   {req}',10,teal,True)
        label(226,y+13,outcome,10)
        c.linkURL(links[i],(54,y,539,y+27))
    title(422,'References and evidence directory')
    for j,(s,url) in enumerate(zip(['Twilio   /   Employee and customer account compromise, August 2022','Cloudflare   /   Phishing response, 9 August 2022','OISF   /   Suricata 8.0.8 command line','OISF   /   Suricata 8.0.8 DNS keywords','Python   /   Socket library','RFC 791   /   Internet Protocol','RFC 768   /   User Datagram Protocol','Python   /   SQLite bindings','SQLite   /   Transactions','OWASP   /   Input validation','OWASP   /   Logging','Project evidence directory'],refs+[base+'tree/main/evidence'])):
        y=393-j*21
        label(54,y,s,11,teal,True)
        c.linkURL(url,(54,y-3,530,y+12))
    title(123,'Conclusion')
    body(96,'The four labs demonstrate interpretation, verification and response under controlled conditions. These results do not estimate production detection rates or learner performance.')
    c.save()

def check():
    def exact(p):
        assert p.exists() and p.name in [q.name for q in p.parent.iterdir()],p
        if p.parent!=Path('.'):
            exact(p.parent)
    for folder in ['.', 'docs','evidence','task_01_network_sniffer','task_02_phishing_awareness','task_03_secure_coding_review','task_04_network_ids']:
        for f in (Path(folder).rglob('*.md') if folder.startswith('task_03') else Path(folder).glob('*.md')):
            for href in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')):
                if href.startswith(('https://','http://')):
                    continue
                name,_,anchor=unquote(href).partition('#')
                target=f.parent/name if name else f
                exact(Path(os.path.normpath(target)))
                if anchor:
                    headings=re.findall('^#+ (.+)$',target.read_text(encoding='utf8'),re.M)
                    assert anchor in [re.sub(r'[^\w -]','',h.lower()).replace(' ','-') for h in headings]
    for path in paths:
        exact(Path(path))
    with fitz.open(pdf) as doc:
        urls=[link['uri'] for page in doc for link in page.get_links()]
        assert urls==links+refs+[base+'tree/main/evidence']
        print('PASS Markdown paths,',len(paths),'evidence files,',len(urls),'PDF links,',len(doc),'pages')

if __name__=='__main__':
    if sys.argv[1]=='report':
        report()
    check()
