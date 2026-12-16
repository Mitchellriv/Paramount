const { chromium } = require('playwright');
const fs = require('fs');
const css = `body{font-family:Arial,sans-serif;margin:40px;color:#111;font-size:13px}
h1{font-size:20px;margin:0}.top{display:flex;justify-content:space-between;border-bottom:2px solid #111;padding-bottom:10px}
.draft{color:#b00;font-weight:bold;font-size:12px;border:2px solid #b00;padding:4px 8px;display:inline-block;margin-top:8px}
table{width:100%;border-collapse:collapse;margin-top:20px}th,td{border:1px solid #999;padding:8px;text-align:left;vertical-align:top}
th{background:#eee}td.n{text-align:right;white-space:nowrap}.tot td{font-weight:bold;background:#f6f6f6}
.box{display:flex;gap:40px;margin-top:16px}.note{margin-top:18px;font-size:12px;color:#333;background:#fff8e1;border:1px solid #e0c060;padding:10px}`;
const hdr = (label) => `<div class="top"><div><h1>Sealmasters Sealcoating Inc</h1>772-782-1150</div>
<div style="text-align:right"><b>${label}</b><br>Job: EST 5962 – Brighton Preschool (SSI)<br><span class="draft">DRAFT – OFFICE REFERENCE ONLY</span></div></div>
<div class="box"><div><b>Bill to</b><br>Ryan Sales &amp; Service (The Ryan Companies)<br>Attn: Ken Melhado<br>14221 SW 120th St., Suite 103<br>Miami, FL 33186</div>
<div><b>Project</b><br>Brighton Preschool<br>Billed in: SEAL MASTERS QuickBooks</div></div>`;
const row=(d,q,r,a)=>`<tr><td>${d}</td><td class="n">${q}</td><td class="n">${r}</td><td class="n">${a}</td></tr>`;
const head=`<tr><th>Description</th><th>Qty</th><th>Rate</th><th>Amount</th></tr>`;
const inv1 = `<html><head><style>${css}</style></head><body>${hdr('INVOICE 1 of 2 – Top Lift (existing invoice, revised)')}
<table>${head}
${row('Top Lift Paving – Install SP9.5 asphalt, .75" compacted, (1) lift. 100% complete.','1,326 SY','$8.47','$11,231.22')}
${row('Asphalt Overages – additional asphalt for high reveal areas, building high points, low spots, extra patching and extra aprons.','47 TN','$120.00','$5,640.00')}
${row('Additional Mobilization Required – parking lot was still being graded and prepped; second mobilization requested by Ken Melhado to return and complete once ready.','1','$4,500.00','$4,500.00')}
<tr class="tot"><td colspan="3">TOTAL</td><td class="n">$21,371.22</td></tr></table>
<div class="note"><b>Changes from the 12/14 invoice:</b><br>
• Overages: 60 TN → 47 TN (13 TN moved to Invoice 2). If the invoice actually shows a different tonnage, subtract 13 from that number instead.<br>
• Remove the "driveway patches 13 tons" wording from the overage description.<br>
• "Change Order – Asphalt $4,500" is renamed to "Additional Mobilization Required." Don't add a second $4,500 line.</div></body></html>`;
const inv2 = `<html><head><style>${css}</style></head><body>${hdr('INVOICE 2 of 2 – Driveways (NEW invoice)')}
<table>${head}
${row('Asphalt Overages – 3 additional driveways paved.','13 TN','$120.00','$1,560.00')}
<tr class="tot"><td colspan="3">TOTAL</td><td class="n">$1,560.00</td></tr></table>
<div class="note">New invoice on the same project (EST 5962). The two invoices together come to $22,931.22, the same as the original 12/14 total.</div></body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for (const [n,h] of [['Brighton_Invoice1_TopLift_DRAFT',inv1],['Brighton_Invoice2_Driveways_DRAFT',inv2]]){
 fs.writeFileSync(n+'.html',h);await p.setContent(h);await p.pdf({path:n+'.pdf',format:'Letter'});
 await p.screenshot({path:n+'.png',fullPage:true});}
await b.close();})();
