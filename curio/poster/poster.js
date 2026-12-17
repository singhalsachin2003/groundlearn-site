(function(){
  var b=document.body;
  if(b.classList.contains('web')){
    var p=document.getElementById('poster'),f=document.getElementById('fit');
    function fit(){var s=Math.min(1,window.innerWidth/1080);p.style.transform='scale('+s+')';f.style.height=(p.offsetHeight*s)+'px';f.style.width=(1080*s)+'px';f.style.margin='0 auto'}
    fit();addEventListener('resize',fit);
  }
})();
