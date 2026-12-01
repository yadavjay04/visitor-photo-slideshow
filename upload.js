const TOKEN_KEY="memorywall_visitor_token";
function token(){let t=localStorage.getItem(TOKEN_KEY);if(!t){t=crypto.randomUUID();localStorage.setItem(TOKEN_KEY,t)}return t}
const form=document.getElementById("upload-form"),status=document.getElementById("status");
form.addEventListener("submit",async e=>{e.preventDefault();status.textContent="Uploading…";
const selected=document.getElementById("photos").files;if(!selected.length){status.textContent="Choose photos first.";return}
const data=new FormData();data.append("name",document.getElementById("visitor-name").value.trim());data.append("visitor_token",token());data.append("consent",document.getElementById("consent").checked?"yes":"no");
for(const f of selected)data.append("photos",f);
try{const res=await fetch("/api/upload",{method:"POST",body:data});const result=await res.json();if(!res.ok)throw new Error(result.error||"Upload failed");status.textContent=result.message;form.reset();}catch(err){status.textContent=err.message}});
