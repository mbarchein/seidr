{
  // the emulator comes only when it is asked for; the click also lets it sound
  const start = document.getElementById('start'), game = document.getElementById('game'), hint = document.getElementById('hint'), border = document.getElementById('border');
  const zoom = () => Math.max(1, Math.min(4, Math.floor(2 * Math.min(document.documentElement.clientWidth / 320, (innerHeight - 170) / 240)) / 2));
  start.onclick = () => {
    start.disabled = true; start.querySelector('span').textContent = 'Loading';
    const s = document.createElement('script'); s.src = 'jsspeccy/jsspeccy.js';
    s.onerror = () => { start.disabled = false; start.querySelector('span').textContent = 'Try again'; };
    s.onload = () => {
      start.hidden = true; start.style.display = 'none'; border.classList.add('on');
      const emu = JSSpeccy(game, { machine: 128, openUrl: 'game.sna', zoom: zoom(), autoStart: true, sandbox: true });
      hint.textContent = 'Press any key to leave the loading screen, then 1 for an easy game or 2 for a normal one.';
      addEventListener('resize', () => { if (!document.fullscreenElement) emu.setZoom(zoom()); });
    };
    document.head.append(s);
  };
}
