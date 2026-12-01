// 画面の上端より上へ流れた章（##）の見出しを、画面の上に1行で表示する。
// 見出しが画面内にある間は表示しない。
(function () {
  var content = document.querySelector('.post-content');
  if (!content) return;
  var headings = [].slice.call(content.querySelectorAll('h2'));
  if (!headings.length) return;

  var bar = document.createElement('nav');
  bar.className = 'sticky-headings';
  bar.setAttribute('aria-label', '現在の章');
  bar.hidden = true;
  var inner = document.createElement('div');
  inner.className = 'wrapper';
  bar.appendChild(inner);
  document.body.appendChild(bar);

  var shown = null;
  var waiting = false;

  function cssPx(name, fallback) {
    var v = parseFloat(getComputedStyle(bar).getPropertyValue(name));
    return isNaN(v) ? fallback : v;
  }

  function update() {
    waiting = false;
    var row = cssPx('--row', 40);
    var pad = cssPx('--pad', 10);
    var current = null;
    for (var i = 0; i < headings.length; i++) {
      if (headings[i].getBoundingClientRect().top >= pad) break;
      current = headings[i];
    }
    // 本文を読み終えて、記事より下を見ているときは消す
    if (content.getBoundingClientRect().bottom < pad * 2 + row) current = null;

    if (current === shown) return;
    shown = current;
    inner.textContent = '';
    bar.hidden = !current;
    if (!current) return;
    var item = document.createElement('button');
    item.type = 'button';
    item.textContent = current.textContent;
    item.addEventListener('click', function () {
      current.scrollIntoView({ block: 'start' });
    });
    inner.appendChild(item);
  }

  function request() {
    if (waiting) return;
    waiting = true;
    window.requestAnimationFrame(update);
  }

  window.addEventListener('scroll', request, { passive: true });
  window.addEventListener('resize', request);
  update();
})();
