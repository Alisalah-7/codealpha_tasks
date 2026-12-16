const pages = [
  ["FIELD GUIDE   /   5–10 MIN","Before you follow a link",
   "Learn to spot a misleading sender, check where a link leads and decide how to respond. Then try ten fictional situations.",
   "<b>01 &nbsp; Check the sender.</b> Expand the full address. A familiar display name can hide an unrelated domain. Even a real account can send an unexpected request.",
   "<b>02 &nbsp; Read the destination.</b> Preview without opening. In bank.example.help.test the site sits under help.test. A padlock protects the connection but cannot prove who you meant to visit.",
   "<aside>One clue rarely settles it. Compare the address, the request and what you expected. When unsure, open a saved bookmark yourself.</aside>"],
  ["DECISION GUIDE","What is pushing you to act?",
   "<b>Urgency and fear</b> shorten your thinking time. A threat to close an account can make an unexpected deadline feel real.",
   "<b>Authority and reward</b> can make exceptions sound reasonable. Pause when a senior title or unexpected prize comes with a request to skip normal checks.",
   "Call a number from your directory or open the official app independently. Use Report Phishing or contact your security team through the usual channel.",
   "<aside><b>Already clicked?</b> Close the page. Report the time and what happened promptly. Avoid opening downloads. If you shared a password, change it through the official service on a trusted device, replace reused copies and ask support to revoke sessions.</aside>"],
  ["FICTIONAL EXERCISE","Spot the signs",
   "Your workplace uses studio.example. Inspect each detail from an unexpected notice. Nothing here opens a site."],
  ["HISTORICAL CASES","Two texts, different outcomes",
   "<b>Twilio · 4 August 2022</b> (discovery). Employees shared credentials after misleading messages. Twilio found unauthorized access to some customer information. An internal-looking request deserves an independent check.",
   '<a target="_blank" rel="noreferrer" href="https://www.twilio.com/en-us/blog/archive/2022/august-2022-social-engineering-attack">Incident Report: Employee and Customer Account Compromise</a>',
   "<b>Cloudflare · 9 August 2022</b> (publication). Employees reported texts leading to an imitation sign-in page. Required physical security keys helped prevent access even when people were fooled.",
   '<a target="_blank" rel="noreferrer" href="https://blog.cloudflare.com/2022-07-sms-phishing-attacks/">The mechanics of a sophisticated phishing scam and how we stopped it</a>',
   "<aside>Practice target • 8 of 10 (80%). This course sets the threshold for practice only. Choose an answer, then check it. External reading is optional.</aside>"]
]
const clues = [
 ["Sender   /   Payroll · notices@studio-pay.test","The name fits, but the domain differs. Ask payroll through the directory."],
 ["Timing   /   Account closure in ten minutes","Fear and a short deadline pressure you to skip verification."],
 ["Destination   /   studio.example.review.test","The controlling domain is review.test. Visit your bookmarked portal instead."],
 ["Legitimate comparison   /   Expected reminder in the official app","You opened the app yourself and the reminder matches a scheduled review. These independent signals support trust."]
]
const questions = [
 ["Sender","A familiar manager emails from a new domain about a transfer.","Reply for confirmation","Call the directory number","Trust the signature",1,"A separate known channel checks identity independently."],
 ["Websites","A benefits site shows a padlock at benefits.example.claim.test. Who controls the parent domain?","claim.test","benefits.example","The padlock issuer",0,"Read from the right. The familiar words are subdomains."],
 ["Pressure","A director asks for an exception before a meeting.","Make a small exception","Ask the sender to restate it","Use the normal approval process",2,"Authority and urgency can undermine routine checks."],
 ["Rewards","An unexpected prize requires a handling fee.","Check the organizer independently","Trust the prize logo","Use the supplied support link",0,"A promised reward can distract from an unusual payment."],
 ["Reporting","A suspicious invoice reaches your team inbox.","Forward it to colleagues","Use the approved reporting tool","Delete it silently",1,"Reporting helps the team protect other recipients."],
 ["Recovery","You clicked a strange link and closed it without typing.","Wait for a warning","Reopen it for proof","Report the click and time",2,"Early reporting helps support assess exposure."],
 ["Recovery","You entered a password on a doubtful page.","Change it via the official app and notify support","Wait for a reset email","Clear browser history only",0,"Replace reused passwords too and request session revocation."],
 ["Websites","A QR code on a sticker offers parking payment.","Trust the printed logo","Open the known parking app","Check only for HTTPS",1,"The app avoids trusting a possibly replaced sticker."],
 ["Pressure","A caller threatens account suspension and requests a one-time code.","Read it after checking caller ID","Ask for their job title","Hang up and call official support",2,"Fear and caller ID are poor evidence. Never share a sign-in code."],
 ["Sender","An expected receipt has a typo. Your app shows the same order.","Treat the typo as proof of fraud","Compare order details in the app","Use the receipt link to confirm",1,"Weigh independent details together. A typo alone proves little."]
]
const panel=document.querySelector("article")
let step, selected, answers
function reset(){step=0;selected=null;answers=[];render()}
function button(label,fn,parent=panel){
 const b=document.createElement("button")
 b.textContent=label
 b.onclick=fn
 parent.append(b)
 return b
}
function render(){
 const i=step-4, q=questions[i], done=answers.length>i
 document.querySelector("#meter").innerHTML='<span>'+ (step<4?'Lesson '+(step+1)+' / 4':q?'Practice '+(i+1)+' / 10':'Review')+'</span><progress aria-label="Course progress" max="14" value="'+step+'"></progress>'
 const nav=document.createElement("nav")
 const next=()=>{step++;selected=null;render()}
 if(step<4){
  const [tag,title,...body]=pages[step]
  panel.innerHTML='<small>'+tag+'</small><h1>'+title+'</h1>'+body.map(t=>'<div><p>'+t+'</p></div>').join('')
  if(step===2){
   const note=document.createElement("aside")
   note.setAttribute("role","status")
   note.textContent="Select a detail to see why it matters."
   for(const [label,text] of clues) button(label,e=>{note.textContent=text;e.currentTarget.setAttribute("aria-pressed","true")})
   panel.append(note)
  }
  if(step)button("Back",()=>{step--;render()},nav)
  button(step===3?"Begin practice":"Continue →",next,nav)
 }else if(q){
  panel.innerHTML='<small>FICTIONAL SCENARIO</small><h1>'+q[1]+'</h1>'
  const choices=q.slice(2,5).map((label,j)=>button(label,()=>{
   selected=j
   choices.forEach((b,k)=>b.setAttribute("aria-pressed",k===j))
   check.disabled=false
  }))
  const check=button(done?"Next →":"Check answer",()=>{
   if(done)return next()
   if(selected===null||answers.length!==i)return
   answers.push(selected)
   render()
  },nav)
  check.disabled=!done&&selected===null
  if(done){
   choices.forEach((b,k)=>{b.disabled=true;b.setAttribute("aria-pressed",k===selected)})
   panel.insertAdjacentHTML("beforeend","<aside><b>"+(selected===q[5]?"Correct":"Try this instead")+" • "+q[2+q[5]]+"</b><br>"+q[6]+"</aside>")
  }
 }else{
  const missed=questions.filter((q,k)=>q[5]!==answers[k]), score=10-missed.length
  panel.innerHTML='<small>RESULTS   /   TARGET 80%</small><h1>'+score+'/10 · '+score*10+'% · '+(score>=8?'Passed':'Keep practicing')+'</h1><aside>Pause • Check the full address • Verify independently • Report promptly</aside><h2>Topic review</h2>'+ (missed.map(q=>'<p><b>'+q[0]+' — '+q[2+q[5]]+'</b><br>'+q[6]+'</p>').join('')||'All topics correct. Keep checking unexpected requests.')
  button("Retry",reset,nav)
 }
 panel.append(nav)
 panel.focus()
 window.scrollTo(0,0)
}
reset()
