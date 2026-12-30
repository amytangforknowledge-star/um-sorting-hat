 // XHS album writes require a fresh, explicit click, after image preparation.
 let albumFilePath='';
 const albumButton=document.createElement('button');
 albumButton.id='album-save-button';
 albumButton.type='button';
 albumButton.className='secondary';
 albumButton.textContent=t('保存到系统相册');
 albumButton.hidden=true;
 albumButton.disabled=true;
 const generateButton=button('生成分院证书 ↓',async function(){
  generateButton.disabled=true;
  albumFilePath='';
  albumButton.hidden=true;
  albumButton.disabled=true;
  try{
   const data=await drawCard(r);
   if(!generateButton.isConnected)return;
   const image=$('#result-image');
   if(image){image.src=data;image.classList.add('ready');}
   if(window.xhs&&window.xhs.miniTool&&typeof window.xhs.miniTool.saveImageToPhotosAlbum==='function'){
    if(typeof window.xhs.miniTool.writeTempFile!=='function'){
     toast('当前环境无法准备相册文件，可长按下方证书或截图保留。');
     return;
    }
    const temporary=await window.xhs.miniTool.writeTempFile({data:data});
    if(!generateButton.isConnected)return;
    if(!temporary||typeof temporary.filePath!=='string'||!temporary.filePath)throw new Error('未生成临时文件');
    albumFilePath=temporary.filePath;
    albumButton.hidden=false;
    albumButton.disabled=false;
    toast('证书已生成，请点击“保存到系统相册”。');
   }else{
    await saveCard(data);
   }
  }catch{
   toast('证书未能准备完成，可长按下方图片或截图保留。');
  }finally{
   generateButton.disabled=false;
  }
 },'primary');
 generateButton.id='save-button';
 albumButton.addEventListener('click',function(event){
  if(!event.isTrusted||!albumFilePath||albumButton.disabled)return;
  if(!window.xhs||!window.xhs.miniTool||typeof window.xhs.miniTool.saveImageToPhotosAlbum!=='function'){
   toast('当前客户端无法保存至相册，可长按下方图片或截图保留。');
   return;
  }
  albumButton.disabled=true;
  try{
   const pending=window.xhs.miniTool.saveImageToPhotosAlbum({filePath:albumFilePath});
   Promise.resolve(pending).then(function(){
    toast('已保存到相册。');
   }).catch(function(){
    toast('相册保存未完成，请检查相册权限，或长按图片保留。');
   }).finally(function(){
    albumButton.disabled=false;
   });
  }catch{
   albumButton.disabled=false;
   toast('相册保存未完成，请检查相册权限，或长按图片保留。');
  }
 });
 copy.append(el('div',{class:'result-actions'},generateButton,albumButton,button('查看学科详情',()=>openUnit(r.unit),'secondary')));
