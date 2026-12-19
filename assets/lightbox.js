// 記事内の画像をクリックすると、画面全体に拡大表示する。
// 閉じるボタンは、画面の右上に固定する。Escキー、画像以外の場所のクリックでも閉じる。
(function () {
  var content = document.querySelector('.post-content');
  if (!content) return;
  var imgs = [].slice.call(content.querySelectorAll('img'));
  if (!imgs.length) return;

  var overlay = document.createElement('div');
  overlay.className = 'lightbox';
  overlay.hidden = true;
  overlay.setAttribute('role', 'dialog');
  overlay.setAttribute('aria-modal', 'true');
  overlay.setAttribute('aria-label', '画像の拡大表示');

  var big = document.createElement('img');
  big.className = 'lightbox-img';
  overlay.appendChild(big);

  var close = document.createElement('button');
  close.type = 'button';
  close.className = 'lightbox-close';
  close.setAttribute('aria-label', '閉じる');
  close.textContent = '×';
  overlay.appendChild(close);

  document.body.appendChild(overlay);

  var opener = null;

  function open(img) {
    opener = img;
    big.src = img.currentSrc || img.src;
    big.alt = img.alt || '';
    overlay.hidden = false;
    document.documentElement.classList.add('lightbox-open');
    close.focus();
  }

  function hide() {
    overlay.hidden = true;
    big.removeAttribute('src');
    document.documentElement.classList.remove('lightbox-open');
    if (opener) opener.focus();
  }

  imgs.forEach(function (img) {
    img.classList.add('zoomable');
    img.tabIndex = 0;
    img.addEventListener('click', function () { open(img); });
    img.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        open(img);
      }
    });
  });

  close.addEventListener('click', hide);
  overlay.addEventListener('click', function (e) {
    if (e.target !== big) hide();
  });
  document.addEventListener('keydown', function (e) {
    if (!overlay.hidden && e.key === 'Escape') hide();
  });
})();
