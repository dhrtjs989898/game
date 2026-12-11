(() => {
  'use strict';

  const portraitMobile = () => matchMedia('(max-width: 650px) and (orientation: portrait) and (pointer: coarse)').matches;
  const hud = document.querySelector('#hud');
  const canvas = document.querySelector('#worldCanvas');
  let runMode = false;
  let frameHandle = 0;
  let frameLoopActive = false;
  let reconnectTimer = 0;
  let reconnectDelay = 1000;
  let slowFrames = 0;
  let lowPowerMode = false;
  let mobileZoomSet = false;
  let webpAssetsAvailable = false;

  const style = document.createElement('style');
  style.id = 'mobilePortraitPwaStyle';
  style.textContent = `
    :root{--safe-top:env(safe-area-inset-top,0px);--safe-right:env(safe-area-inset-right,0px);--safe-bottom:env(safe-area-inset-bottom,0px);--safe-left:env(safe-area-inset-left,0px);--keyboard-height:0px}
    html,body{overscroll-behavior:none}
    #pwaInstallBanner{position:fixed;z-index:20;left:50%;bottom:calc(14px + var(--safe-bottom));transform:translateX(-50%);display:none;align-items:center;gap:9px;width:min(440px,calc(100vw - 24px));padding:10px 12px;border:1px solid #fff;border-radius:16px;background:#fffdf0f2;box-shadow:0 8px 28px #30343b28;pointer-events:auto;font-size:12px}
    #pwaInstallBanner.show{display:flex}#pwaInstallBanner span{flex:1;line-height:1.4}#pwaInstallBanner button{min-height:40px;padding:0 12px;border:0;border-radius:11px;background:#8985ed;color:#fff;font-weight:850}#pwaInstallBanner [data-pwa-dismiss]{background:#eeece6;color:#464951;min-width:40px;padding:0}
    #orientationOverlay{position:fixed;inset:0;z-index:50;display:none;place-items:center;padding:28px;background:#fffdf0;color:#30343b;text-align:center;font-weight:900;font-size:20px}
    #connectionStatus{position:fixed;z-index:5;left:50%;top:calc(72px + var(--safe-top));transform:translateX(-50%);padding:5px 9px;border-radius:20px;background:#fffdf0d9;color:#686d70;font-size:9px;font-weight:800;pointer-events:none}
    #connectionStatus[data-state="online"]{color:#32865a}#connectionStatus[data-state="offline"]{color:#b16e54}
    #mobileActions{position:fixed;z-index:4;right:calc(12px + var(--safe-right));bottom:calc(84px + var(--safe-bottom));display:none;flex-direction:column;gap:8px;pointer-events:auto}
    #mobileActions button{min-width:78px;min-height:48px;padding:7px 10px;border:1px solid #fff;border-radius:15px;background:#fffdf0ed;color:#30343b;font-size:12px;font-weight:900;box-shadow:0 5px 18px #30343b20;touch-action:none}
    #mobileActions button:disabled{opacity:.48}#mobileActions #runToggle[aria-pressed="true"]{background:#8985ed;color:#fff}
    .mobile-only-hotbar{display:none}
    @media (max-width:650px) and (orientation:portrait) and (pointer:coarse){
      html,body{width:100%;height:100%;min-height:100%;overflow:hidden;touch-action:pan-x pan-y;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}
      #game,#hud,#spacePage{height:100vh;height:100dvh;min-height:0}#worldCanvas{touch-action:none}
      #hud{padding:var(--safe-top) var(--safe-right) var(--safe-bottom) var(--safe-left)}
      .profile-card{left:calc(8px + var(--safe-left));top:calc(8px + var(--safe-top));padding:5px 8px;gap:7px;min-height:43px;max-width:45vw}
      .profile-card img{width:32px;height:32px}.profile-card strong{max-width:27vw;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:10px}.profile-card small{display:none}
      .location-pill{left:calc(8px + var(--safe-left));right:auto;top:calc(57px + var(--safe-top));transform:none;max-width:52vw;overflow:hidden;text-overflow:ellipsis;padding:6px 9px;font-size:8px;letter-spacing:.04em}
      .world-icon-btn{top:calc(8px + var(--safe-top));width:44px;height:44px}.friends-toggle{right:calc(66px + var(--safe-right))}.chat-toggle{right:calc(12px + var(--safe-right))}
      .scene-exit{top:calc(60px + var(--safe-top));right:calc(12px + var(--safe-right));min-height:40px}
      #connectionStatus{top:calc(106px + var(--safe-top));left:auto;right:calc(12px + var(--safe-right));transform:none}
      #pwaInstallBanner{bottom:calc(148px + var(--safe-bottom))}
      #leftStack{position:fixed;left:calc(8px + var(--safe-left));right:auto;top:calc(104px + var(--safe-top));bottom:calc(150px + var(--safe-bottom));width:min(190px,48vw);max-height:none;display:flex;flex-direction:column;gap:8px;overflow:hidden;pointer-events:none;z-index:30}
      #leftStack>#currentPlayersPanel,#leftStack>#chatPanel{width:100%;min-width:0;max-height:none;flex:0 0 auto;pointer-events:auto}
      #chatPanel{position:relative;z-index:31;touch-action:pan-y;pointer-events:auto!important}#chatPanel .chat-form,#chatPanel .chat-form input,#chatPanel .chat-form button{position:relative;z-index:32;pointer-events:auto!important}#chatPanel .chat-form input{user-select:text;-webkit-user-select:text;touch-action:manipulation}
      #currentPlayersPanel{padding:7px 9px}#currentPlayersRows{gap:4px}.current-player-notice .current-player-name,.current-player-notice .arrival-text{font-size:9px}
      #chatPanel:not(.space-chat),#chatPanel.space-chat{position:relative;inset:auto;left:auto;right:auto;top:auto;bottom:auto;width:100%;max-height:min(28dvh,210px);padding:8px 34px 3px 9px;gap:4px;overflow:hidden}
      #chatPanel h3{font-size:9px;margin:0;padding-right:0}#chatPanel .chat-log,#chatPanel.space-chat .chat-log{height:auto;min-height:0;max-height:54px;flex:0 1 auto;gap:3px;padding:2px 0}
      #chatPanel .chat-line,#chatPanel.space-chat .chat-line{font-size:9px;line-height:1.35}#chatPanel .chat-form{flex:0 0 auto;gap:4px;margin:0;width:100%}
      #chatPanel .chat-form input{min-width:0;height:38px;padding:6px 8px;font-size:16px}#chatPanel .chat-form button{min-width:44px;min-height:38px;padding:0 8px;font-size:10px}
      #chatPanel [data-close-chat]{top:4px;right:4px;width:40px;height:40px;font-size:18px}
      #chatPanel:not(.space-chat){right:auto;padding-bottom:3px}#chatPanel.space-chat{padding-right:34px;padding-bottom:3px}
      #friendsPanel.friends-panel,#hud.has-chat #friendsPanel.open{position:fixed;left:0;right:0;top:auto;bottom:0;width:100%;max-width:none;max-height:60dvh;padding:20px 16px calc(16px + var(--safe-bottom));border-radius:22px 22px 0 0;overflow:auto;z-index:21}
      #friendsPanel.friends-panel::before,.tool-panel::before{content:"";position:absolute;left:50%;top:8px;width:40px;height:4px;border-radius:5px;background:#c9c6bd;transform:translateX(-50%)}
      #livePlayerRows.player-roster{max-height:calc(60dvh - 80px);overflow:auto}
      .hotbar{left:calc(8px + var(--safe-left));right:calc(8px + var(--safe-right));bottom:calc(8px + var(--safe-bottom));width:auto;max-width:none;transform:none;gap:5px;padding:5px;overflow-x:auto;justify-content:flex-start;scrollbar-width:none;white-space:nowrap;z-index:5}
      .hotbar::-webkit-scrollbar{display:none}.hotbar button{flex:0 0 44px;width:44px;height:44px;min-width:44px;min-height:44px;padding:0;font-size:0;display:grid;place-items:center}.hotbar button::first-letter{font-size:22px}
      .hotbar .mobile-only-hotbar{display:grid}
      .mobile-pad{display:block;position:fixed;left:calc(12px + var(--safe-left));bottom:calc(76px + var(--safe-bottom));width:132px;height:132px;z-index:5}
      .mobile-pad button{width:44px;height:44px;min-width:44px;min-height:44px;border-radius:14px;font-size:17px;touch-action:none;user-select:none;-webkit-user-select:none}
      .mobile-pad [data-step="up"]{left:44px;top:0}.mobile-pad [data-step="left"]{left:0;top:44px}.mobile-pad [data-step="down"]{left:44px;top:88px}.mobile-pad [data-step="right"]{left:88px;top:44px}
      #mobileActions{display:flex;bottom:calc(80px + var(--safe-bottom))}
      body.pwa-banner-visible .mobile-pad,body.pwa-banner-visible #mobileActions{opacity:0;pointer-events:none}
      .tool-panel,.tool-panel.open{position:fixed;left:0;right:0;top:auto;bottom:0;transform:none;width:100%;max-width:none;max-height:72dvh;padding:26px 16px calc(16px + var(--safe-bottom));border-radius:22px 22px 0 0;overflow:auto;z-index:22}
      #customizePanel.tool-panel,#inventoryPanel.tool-panel,#emotePanel.tool-panel{max-height:72dvh;overflow:auto}
      .tool-panel .tool-close{position:absolute;top:12px;right:12px;width:44px;height:44px;min-width:44px;min-height:44px;float:none;z-index:2;font-size:18px}
      #customizePanel .camera-brand-grid{max-height:24dvh}#emotePanel{max-height:60dvh}
      #start .panel{width:calc(100vw - 24px);max-height:calc(100dvh - 24px - var(--safe-top) - var(--safe-bottom));overflow:auto;padding:20px}
      #start .worlds,.discovery-grid{grid-template-columns:1fr}.discovery-card{width:100%}.discover-wrap{padding-left:12px;padding-right:12px}
      .space-layout{min-height:100dvh;padding-top:calc(80px + var(--safe-top));padding-bottom:calc(96px + var(--safe-bottom))}.space-topbar{top:calc(8px + var(--safe-top))}.space-doors{bottom:calc(8px + var(--safe-bottom))}
      .space-avatar{max-height:18dvh;bottom:calc(58px + var(--safe-bottom))}
      #hud.keyboard-open #leftStack{top:auto;bottom:calc(var(--keyboard-height) + 8px + var(--safe-bottom));left:8px;right:8px;width:auto;max-height:min(44dvh,calc(100dvh - var(--keyboard-height) - 140px));overflow:auto;z-index:25}
      #hud.keyboard-open .profile-card,#hud.keyboard-open .location-pill,#hud.keyboard-open .hotbar,#hud.keyboard-open .mobile-pad,#hud.keyboard-open #mobileActions,#hud.keyboard-open #friendsToggle{opacity:0;pointer-events:none}
      #hud.keyboard-open #chatPanel{max-height:42dvh}
    }
    @media (orientation:landscape) and (pointer:coarse) and (max-height:650px){#orientationOverlay{display:grid}}
  `;

  // The old generated stylesheet had a second mobile panel layout. Keep its
  // desktop rules, and let this single portrait block own the touch layout.
  for (const sheet of document.head.querySelectorAll('style')) {
    try {
      for (let i = sheet.sheet.cssRules.length - 1; i >= 0; i--) {
        const rule = sheet.sheet.cssRules[i];
        if (rule.cssText.includes('#leftStack') && rule.cssText.includes('#chatPanel') && rule.cssText.includes('max-width: 650px')) sheet.sheet.deleteRule(i);
      }
    } catch (_) {}
  }
  document.head.append(style);

  const poseHotbarButton = document.createElement('button');
  poseHotbarButton.type = 'button';
  poseHotbarButton.className = 'mobile-only-hotbar';
  poseHotbarButton.textContent = '🕺 포즈';
  poseHotbarButton.setAttribute('aria-label','아바타 포즈 설정');
  document.querySelector('.hotbar').append(poseHotbarButton);
  poseHotbarButton.addEventListener('click',() => togglePanel('customizePanel'));

  const orientation = document.createElement('div');
  orientation.id = 'orientationOverlay';
  orientation.textContent = '화면을 세로로 돌려주세요';
  orientation.setAttribute('role', 'status');
  orientation.setAttribute('aria-live', 'polite');
  document.body.append(orientation);

  const status = document.createElement('div');
  status.id = 'connectionStatus';
  status.dataset.state = 'offline';
  status.textContent = '오프라인';
  document.body.append(status);
  const setConnection = (state, label) => { status.dataset.state = state; status.textContent = label; };

  const actions = document.createElement('div');
  actions.id = 'mobileActions';
  actions.innerHTML = '<button type="button" id="runToggle" aria-pressed="false">걷기</button><button type="button" id="interactTouch" disabled>입장</button>';
  hud.append(actions);
  const runButton = actions.querySelector('#runToggle');
  runButton.addEventListener('click', () => {
    runMode = !runMode;
    runButton.setAttribute('aria-pressed', String(runMode));
    runButton.textContent = runMode ? '달리기' : '걷기';
  });
  actions.querySelector('#interactTouch').addEventListener('click', event => { event.stopPropagation(); interact(); });

  function syncInteractionButton() {
    const button = actions.querySelector('#interactTouch');
    const hint = document.querySelector('#interactionHint');
    const enabled = spaceOpen || !!pending || hint.classList.contains('show');
    button.disabled = !enabled;
    button.textContent = spaceOpen ? '광장으로' : (pending?.type === 'fountain' || hint.textContent.includes('촬영') ? '촬영' : '입장');
  }
  const originalHint = updateInteractionHint;
  updateInteractionHint = function() { originalHint(); syncInteractionButton(); };
  syncInteractionButton();

  const keyForStep = {up:'ArrowUp',down:'ArrowDown',left:'ArrowLeft',right:'ArrowRight'};
  document.querySelectorAll('.mobile-pad [data-step]').forEach(button => {
    const release = event => {
      const key = keyForStep[button.dataset.step];
      if (key) keys.delete(key);
      player.runRequested = false;
      if (event) event.preventDefault();
    };
    button.addEventListener('pointerdown', event => {
      if (!portraitMobile()) return;
      event.preventDefault(); event.stopPropagation();
      keys.add(keyForStep[button.dataset.step]);
      player.runRequested = runMode;
      cancelPlayerAction();
      try { button.setPointerCapture(event.pointerId); } catch (_) {}
    });
    button.addEventListener('pointerup', release);
    button.addEventListener('pointercancel', release);
    button.addEventListener('lostpointercapture', release);
    button.addEventListener('contextmenu', event => event.preventDefault());
  });

  const originalFrame = frame;
  frame = function mobileAwareFrame(ts) {
    frameHandle = 0;
    if (document.hidden) { frameLoopActive = false; return; }
    frameLoopActive = true;
    if (runMode && keys.size) player.runRequested = true;
    const start = performance.now();
    originalFrame(ts);
    const elapsed = performance.now() - start;
    slowFrames = elapsed > 24 ? slowFrames + 1 : Math.max(0, slowFrames - 1);
    if (slowFrames >= 40) lowPowerMode = true;
    else if (slowFrames === 0) lowPowerMode = false;
  };
  const nativeRequestAnimationFrame = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = callback => {
    const id = nativeRequestAnimationFrame(callback);
    if (callback === frame) frameHandle = id;
    return id;
  };
  for (const name of ['fxDrawDust','fxDrawAmbient','fxDrawCloudParallax']) {
    if (typeof window[name] === 'function') {
      const drawEffect = window[name];
      window[name] = function(...args) { if (!lowPowerMode) return drawEffect.apply(this,args); };
    }
  }
  const originalResize = resize;
  resize = function() {
    originalResize();
    if (portraitMobile()) {
      if (!mobileZoomSet) { worldZoom = 2.35; cameraMode = 'follow'; cameraReady = false; mobileZoomSet = true; }
      FX.cam.z = Math.min(FX.cam.z || 2.35, 2.6);
      if (!spaceOpen) leftStack.append(currentPlayersPanel,document.querySelector('#chatPanel'));
    } else if (!matchMedia('(pointer: coarse)').matches) mobileZoomSet = false;
    syncInteractionButton();
  };
  const originalBegin = begin;
  begin = function(...args) {
    const result = originalBegin.apply(this,args);
    if (portraitMobile()) leftStack.append(currentPlayersPanel,document.querySelector('#chatPanel'));
    return result;
  };
  const originalLeaveSpace = _leaveSpace;
  _leaveSpace = function(...args) {
    const result = originalLeaveSpace.apply(this,args);
    if (portraitMobile()) leftStack.append(currentPlayersPanel,document.querySelector('#chatPanel'));
    return result;
  };

  const originalNearestObject = nearestObject;
  nearestObject = function(x,y) {
    if (!portraitMobile()) return originalNearestObject(x,y);
    const point = worldFromScreen(x,y);
    let best = null, bestDistance = Infinity;
    for (const place of places) {
      const distance = Math.hypot(point.x-place.px,point.y-place.py);
      const threshold = (place.type === 'fountain' ? .11 : .095);
      if (distance < threshold && distance < bestDistance) { best = place; bestDistance = distance; }
    }
    return best;
  };
  const originalFxCamUpdate = fxCamUpdate;
  fxCamUpdate = function(dt) {
    if (spaceOpen && portraitMobile()) {
      const rect = roomRect(currentSpace), zoom = 1.1;
      const playerX = rect.x + rect.width * player.px;
      const playerY = rect.y + rect.height * player.py;
      const halfW = innerWidth / (2 * zoom), halfH = innerHeight / (2 * zoom);
      const clamp = (value,min,max,center) => min <= max ? Math.max(min,Math.min(max,value)) : center;
      FX.cam.x = clamp(playerX,rect.x+halfW,rect.x+rect.width-halfW,rect.x+rect.width/2);
      FX.cam.y = clamp(playerY-innerHeight*.10/zoom,rect.y+halfH,rect.y+rect.height-halfH,rect.y+rect.height/2);
      FX.cam.z = zoom; FX.cam.init = true;
      return;
    }
    originalFxCamUpdate(dt);
  };
  const originalMoveAtPointer = moveAtPointer;
  moveAtPointer = function(point,event) {
    if (spaceOpen && portraitMobile() && FX.cam.init) {
      point = {x:(point.x-innerWidth/2)/FX.cam.z+FX.cam.x,y:(point.y-innerHeight/2)/FX.cam.z+FX.cam.y};
    }
    return originalMoveAtPointer(point,event);
  };

  // Preserve desktop wheel zoom; two-finger touch gestures never alter zoom.
  if (canvas) canvas.addEventListener('touchmove', event => {
    if (portraitMobile() && event.touches.length > 1) { event.preventDefault(); event.stopImmediatePropagation(); }
  }, {capture:true,passive:false});
  const input = document.querySelector('#chatInput');
  const updateViewport = () => {
    const viewport = window.visualViewport;
    const keyboard = viewport ? Math.max(0, innerHeight - viewport.height - viewport.offsetTop) : 0;
    document.documentElement.style.setProperty('--keyboard-height', `${keyboard}px`);
    if (input && document.activeElement === input && keyboard > 100) hud.classList.add('keyboard-open');
    else if (!input || document.activeElement !== input) hud.classList.remove('keyboard-open');
  };
  input.addEventListener('focus', () => {
    leftStack.append(currentPlayersPanel, document.querySelector('#chatPanel'));
    hud.classList.add('keyboard-open');
    updateViewport();
  });
  input.addEventListener('blur', () => setTimeout(() => {
    if (document.activeElement !== input) {
      hud.classList.remove('keyboard-open');
      if (!spaceOpen && !portraitMobile()) hud.append(document.querySelector('#chatPanel'));
    }
    updateViewport();
  }, 120));
  if (window.visualViewport) {
    visualViewport.addEventListener('resize', updateViewport);
    visualViewport.addEventListener('scroll', updateViewport);
  }

  let installPrompt = null;
  const banner = document.createElement('div');
  banner.id = 'pwaInstallBanner';
  banner.innerHTML = '<span></span><button type="button" id="pwaInstallAction">앱 설치</button><button type="button" data-pwa-dismiss aria-label="닫기">×</button>';
  document.body.append(banner);
  const bannerText = banner.querySelector('span');
  const installAction = banner.querySelector('#pwaInstallAction');
  const showBanner = () => { banner.classList.add('show'); document.body.classList.add('pwa-banner-visible'); };
  const hideBanner = () => { banner.classList.remove('show'); document.body.classList.remove('pwa-banner-visible'); };
  const dismissBanner = () => { localStorage.setItem('cc_pwa_install_dismissed','1'); hideBanner(); };
  banner.querySelector('[data-pwa-dismiss]').addEventListener('click', dismissBanner);
  const isIos = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const isStandalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  if (!isStandalone && localStorage.getItem('cc_pwa_install_dismissed') !== '1') {
    if (isIos) {
      bannerText.textContent = '앱처럼 사용하려면 공유 버튼에서 “홈 화면에 추가”를 선택하세요.';
      installAction.hidden = true;
      showBanner();
    }
  }
  window.addEventListener('beforeinstallprompt', event => {
    event.preventDefault(); installPrompt = event;
    if (!isStandalone && localStorage.getItem('cc_pwa_install_dismissed') !== '1') {
      bannerText.textContent = 'CAMERA CLUB을 홈 화면에 설치해 빠르게 열어보세요.';
      installAction.hidden = false; showBanner();
    }
  });
  installAction.addEventListener('click', async () => {
    if (!installPrompt) return;
    installPrompt.prompt(); await installPrompt.userChoice;
    installPrompt = null; hideBanner();
  });
  window.addEventListener('appinstalled', hideBanner);

  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1')) {
    window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {}));
  }

  connectRealtime = function() {
    if (!('WebSocket' in window) || location.protocol === 'file:' || socket || document.hidden) {
      if (location.protocol === 'file:') setConnection('offline','로컬 파일 모드');
      return;
    }
    const override = window.CC_WS_URL || document.querySelector('meta[name="cc-ws-url"]')?.content;
    const defaultScheme = location.protocol === 'https:' ? 'wss:' : 'ws:';
    const url = override || `${defaultScheme}//${location.host}/ws`;
    setConnection('reconnecting','연결 중');
    try {
      socket = new WebSocket(url);
      socket.onopen = () => {
        reconnectDelay = 1000; clearTimeout(reconnectTimer); reconnectTimer = 0;
        setConnection('online','연결됨'); publishPresence(); syncOnlineRoster();
      };
      socket.onmessage = event => { try { receiveRoomMessage(JSON.parse(event.data)); } catch (_) {} };
      socket.onclose = () => {
        socket = null; remote.clear(); clearArrivalNotices(); syncOnlineRoster();
        setConnection(navigator.onLine ? 'reconnecting' : 'offline', navigator.onLine ? '재연결 중' : '오프라인');
        if (started && !document.hidden) {
          reconnectTimer = setTimeout(() => { connectRealtime(); }, reconnectDelay);
          reconnectDelay = Math.min(reconnectDelay * 2, 15000);
        }
      };
      socket.onerror = () => { if (socket) socket.close(); };
    } catch (_) {
      socket = null; setConnection('offline','오프라인');
      if (started) { reconnectTimer = setTimeout(connectRealtime,reconnectDelay); reconnectDelay = Math.min(reconnectDelay*2,15000); }
    }
  };

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      if (frameHandle) cancelAnimationFrame(frameHandle);
      frameHandle = 0;
      frameLoopActive = false;
      clearTimeout(reconnectTimer);
      if (socket) socket.close();
      return;
    }
    lastTime = performance.now();
    if (started && !frameLoopActive) frameHandle = requestAnimationFrame(frame);
    if (started) { connectRealtime(); publishPresence(); }
  });
  window.addEventListener('online', () => { if (started) connectRealtime(); });
  window.addEventListener('offline', () => setConnection('offline','오프라인'));
  window.addEventListener('resize', resize);
  window.addEventListener('orientationchange', () => setTimeout(resize,120));

  // Prefer matching WebP derivatives for image assets while preserving the PNG fallback.
  const srcDescriptor = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');
  const webpPending = new WeakSet();
  if (srcDescriptor?.get && srcDescriptor?.set) {
    Object.defineProperty(HTMLImageElement.prototype,'src',{
      configurable: true, enumerable: srcDescriptor.enumerable,
      get() { return srcDescriptor.get.call(this); },
      set(value) {
        const png = String(value);
        if (webpAssetsAvailable && /\.png(?:[?#].*)?$/i.test(png) && !png.startsWith('data:') && !webpPending.has(this)) {
          const webp = png.replace(/\.png(?=([?#]|$))/i,'.webp');
          webpPending.add(this);
          const fallback = () => {
            if (this.dataset.webpFallbackDone === '1') return;
            this.dataset.webpFallbackDone = '1';
            this.removeEventListener('error', fallback);
            srcDescriptor.set.call(this,png);
          };
          this.addEventListener('error',fallback,{once:true});
          srcDescriptor.set.call(this,webp);
        } else srcDescriptor.set.call(this,png);
      }
    });
  }
  document.querySelectorAll('img[src$=".png"]').forEach(image => {
    const original = image.getAttribute('src');
    image.removeAttribute('src');
    image.src = original;
  });
  if (location.protocol !== 'file:') {
    fetch('./img/camera_club_avatar_2d.webp',{method:'HEAD'}).then(response => {
      if (!response.ok) return;
      webpAssetsAvailable = true;
      const appImages = [mainWorldBackground,...avatars,...Object.values(characterImages),...Object.values(characterPoseImages).flat(),...extraCharacters,...Object.values(spaces).map(space => space.image)];
      appImages.filter(image => image instanceof HTMLImageElement && /\.png(?:[?#].*)?$/i.test(image.src)).forEach(image => {
        const png = image.src;
        webpPending.delete(image);
        delete image.dataset.webpFallbackDone;
        image.src = png;
      });
    }).catch(()=>{});
  }

  // Wire touch controls and camera sizing before the existing automatic world start.
  resize();
  begin();
})();
