const $ = selector => document.querySelector(selector)
const labels = ['TCP','UDP','ICMP','DNS','HTTP']
const element = (tag, text, parent) => {
  const node = document.createElement(tag)
  node.textContent = text
  parent.append(node)
  return node
}
let version = 0
let rows = []
function details(record, button) {
  const panel = $('#details')
  panel.replaceChildren()
  if (!record) {
    panel.textContent = 'Select a protocol button to inspect a packet.'
    return
  }
  document.querySelectorAll('td button').forEach(b => b.setAttribute('aria-pressed', b === button))
  for (const [key,value] of [
    ['Timestamp',record.utc], ['Layers','IPv4 → '+record.transport+(record.protocol===record.transport?'':' → '+record.protocol)],
    ['Source',address(record.source,record.sport)],['Destination',address(record.destination,record.dport)],
    ['IPv4 + next header + payload',[record.ip_header,record.next_header,record.payload].join(' + ')+' = '+record.length+' B']
  ]) element('b',value,element('p',key,panel))
  element('code',record.preview,panel)
}
const address = (ip,port) => port===null ? ip : ip+':'+port
function render(data) {
  rows = data?.rows || []
  const stats = data?.stats || {count:0,bytes:0,mean:0}
  for (const sel of ['#summary','#mix','#time','tbody','#notice']) $(sel).replaceChildren()
  for (const [label,value] of [['Packets',stats.count],['Total bytes',stats.bytes],['Mean size',stats.mean.toFixed(1)+' B']]) {
    element('b',value,element('article',label,$('#summary')))
  }
  $('#filter').disabled = !data
  $('#csv').disabled = $('#json').disabled = !rows.length
  details(null)
  if (!rows.length) {
    $('#mix').textContent = 'No protocol counts yet.'
    $('#time').textContent = 'Run an analysis to plot packet sizes.'
    element('td','No records',element('tr','',$('tbody'))).colSpan=5
    return
  }
  for (const label of labels) {
    const count = stats.distribution[label] || 0
    const line = element('div',label,$('#mix'))
    const bar = element('progress','',line)
    bar.max = stats.count
    bar.value = count
    bar.setAttribute('aria-label',label+' count')
    element('span',count,line)
  }
  const peak = Math.max(...rows.map(r=>r.length))
  for (const r of rows) {
    const column = element('div',r.length,$('#time'))
    element('i','',column).style.height = (84*r.length/peak)+'px'
    element('span',r.utc.slice(17,19)+'s',column)
    const tr = element('tr','',$('tbody'))
    element('td',r.utc.slice(11,19),tr)
    const btn = element('button',r.protocol,element('td','',tr))
    btn.setAttribute('aria-label','Inspect '+r.protocol+' at '+r.utc.slice(11,19))
    btn.onclick = ()=>details(r,btn)
    element('td',address(r.source,r.sport),tr)
    element('td',address(r.destination,r.dport),tr)
    element('td',r.length,tr)
  }
  details(rows[0],$('td button'))
}
function clearDesk() {
  version++
  $('#filter').value = 'All'
  $('#status').className = ''
  $('#status').textContent = 'Ready to analyze ten offline samples. No interface capture.'
  $('#receipt').textContent = ''
  render(null)
}
async function loadRecords() {
  const id = ++version
  const filter = $('#filter').value
  $('#csv').disabled = $('#json').disabled = true
  $('#notice').textContent = ''
  $('#status').className = ''
  try {
    const response = await fetch('/records?label='+filter)
    if (!response.ok) throw Error()
    const data = await response.json()
    if (id!==version) return
    render(data)
    $('#status').textContent = 'Offline samples · '+filter+' · 01 Jan 2026, 12:00 UTC · select a label for details'
  } catch {
    if (id!==version) return
    clearDesk()
    $('#status').className = 'error'
    $('#status').textContent = 'Analysis unavailable. Check the local server and retry Analyze samples.'
  }
}
$('#clear').onclick = clearDesk
$('#run').onclick = $('#reset').onclick = ()=>{clearDesk();loadRecords()}
$('#filter').onchange = loadRecords
for (const fmt of ['csv','json']) {
  $('#'+fmt).onclick = async ()=>{
    const id = version
    try {
      const response = await fetch('/export.'+fmt+'?label='+$('#filter').value)
      if (!response.ok) throw Error()
      const blob = await response.blob()
      if (id!==version) return
      const link = document.createElement('a')
      link.href = URL.createObjectURL(blob)
      link.download = 'synthetic-'+$('#filter').value+'.'+fmt
      link.click()
      setTimeout(()=>URL.revokeObjectURL(link.href),1000)
      $('#notice').textContent = 'Prepared '+link.download+' · '+rows.length+' records'
    } catch {
      if (id===version) $('#notice').textContent = 'Export unavailable. Please retry.'
    }
  }
}
$('#send').onclick = async ()=>{
  const id = version
  $('#send').disabled = true
  try {
    const response = await fetch('/exchange',{method:'POST',headers:{'X-Lab':'local'}})
    if (!response.ok) throw Error()
    const r = await response.json()
    if (id===version) $('#receipt').textContent = 'Received “'+r.message+'” · '+r.bytes+' payload bytes · '+r.host+':'+r.sender+' → '+r.host+':'+r.receiver
  } catch {
    if (id===version) $('#receipt').textContent = 'UDP unavailable. Check local socket permissions.'
  } finally {$('#send').disabled=false}
}
clearDesk()
