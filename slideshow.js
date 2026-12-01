const stage=document.getElementById("stage"),empty=document.getElementById("empty"),counter=document.getElementById("counter");let photos=[],index=0,timer;
async function load(){try{const r=await fetch("/api/photos");photos=await r.json();render()}catch(e){console.error(e)}}
function render(){stage.innerHTML="";if(!photos.length){empty.classList.remove("hidden");counter.textContent="";return}empty.classList.add("hidden");
photos.forEach((p,i)=>{const img=document.createElement("img");img.src=p.url;img.alt="Shared visitor photo";if(i===index)img.classList.add("active");stage.appendChild(img)});counter.textContent=`${index+1} / ${photos.length}`;clearInterval(timer);timer=setInterval(next,10000)}
function next(){if(!photos.length)return;index=(index+1)%photos.length;render()}
document.getElementById("fullscreen").addEventListener("click",()=>{if(!document.fullscreenElement)document.documentElement.requestFullscreen?.();else document.exitFullscreen?.()});
load();setInterval(load,30000);
