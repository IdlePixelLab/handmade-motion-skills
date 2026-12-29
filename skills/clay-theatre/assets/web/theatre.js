(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const house = $("house"),
    stage = $("stage"),
    poster = $("poster"),
    canvas = $("picture");
  const ctx = canvas.getContext("2d", { alpha: false, desynchronized: true });
  const guide = $("guide"),
    scrub = $("scrub"),
    play = $("play"),
    tip = $("tip"),
    book = JSON.parse($("book").textContent);
  const reels = { frames: [], hand: [], day: [], dusk: [], night: [], detail: [], thumb: [] };
  for (const node of document.querySelectorAll("script[data-reel]")) {
    reels[node.dataset.reel].push(...JSON.parse(node.textContent));
    node.remove();
  }
  let pcm64 = $("sounds").textContent.trim();
  $("sounds").remove();
  const steps = book.stages,
    views = book.views,
    frameRate = book.rate,
    total = reels.frames.length,
    last = total - 1;
  const hover = matchMedia("(hover:hover)").matches,
    reduced = matchMedia("(prefers-reduced-motion:reduce)").matches;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ico = (name) => '<svg aria-hidden="true"><use href="#i-' + name + '"/></svg>';
  function use(element, name) {
    element.querySelector("use").setAttribute("href", "#i-" + name);
  }
  function label(button, t) {
    button.title = t;
    button.setAttribute("aria-label", t);
  }
  function stateButton(btn, n, tx) {
    use(btn, n);
    btn.querySelector("span").textContent = tx;
  }
  function toast(t, d = 1760) {
    let m = $("message");
    m.textContent = t;
    m.hidden = false;
    clearTimeout(toast.t);
    toast.t = setTimeout(() => (m.hidden = true), d);
  }
  function note(t, i) {
    if (t === note.old) return;
    note.old = t;
    tip.replaceChildren();
    if (i) tip.insertAdjacentHTML("afterbegin", ico(i));
    tip.append(document.createTextNode(t));
  }
  function bytes(s) {
    if (typeof Uint8Array.fromBase64 === "function") return Uint8Array.fromBase64(s);
    const b = atob(s),
      out = new Uint8Array(b.length);
    for (let i = 0; i < b.length; i++) out[i] = b.charCodeAt(i);
    return out;
  }
  // In-flight decodes are coalesced. Keep the frame most recently requested,
  // even when the user has already moved on before an earlier decode finished.
  const memory = new Map(),
    inflight = new Map();
  let wanted = "",
    visible = "",
    pose = views[0].pose,
    mode = "watch",
    view = 0,
    angle = 0,
    chapter = 0,
    detail = 0;
  let mainState = "cover",
    backdrop = null,
    playing = null,
    holdFrame = 0,
    isProjecting = false;
  const capacity = hover ? 18 : 11;
  function release(item) {
    if (item && item.close) item.close();
  }
  function cache(id, pic) {
    memory.set(id, pic);
    for (const [name, img] of memory) {
      if (memory.size <= capacity) break;
      if (name === wanted || name === visible || name === id) continue;
      memory.delete(name);
      release(img);
    }
  }
  function decode(key, n) {
    const id = key + n;
    if (memory.has(id)) {
      const hit = memory.get(id);
      memory.delete(id);
      memory.set(id, hit);
      return Promise.resolve(hit);
    }
    if (inflight.has(id)) return inflight.get(id);
    const pending = (async () => {
      const data = reels[key][n];
      let image;
      if (window.createImageBitmap) {
        try {
          image = await createImageBitmap(new Blob([bytes(data)], { type: "image/webp" }));
        } catch {
          /* Use the DOM decoder on engines without WebP bitmaps. */
        }
      }
      if (!image) {
        image = new Image();
        image.src = "data:image/webp;base64," + data;
        await image.decode();
      }
      cache(id, image);
      return image;
    })().finally(() => inflight.delete(id));
    inflight.set(id, pending);
    return pending;
  }
  function activeReel(key,n) {
    return key === "frames" && mode === "make" && reels.hand[n] ? "hand" : key;
  }
  function prepare(key, n) {
    key = activeReel(key, n);
    if (n < 0 || n >= reels[key].length || inflight.size > 6) return;
    decode(key, n).catch(() => {});
  }
  function show(key, n) {
    key = activeReel(key,n);
    n = clamp(Math.round(n), 0, reels[key].length - 1);
    const id = key + n;
    wanted = id;
    stage.dataset.requested = id;
    if (visible === id) return;
    function draw(img) {
      if (wanted !== id || visible === id) return;
      if (canvas.width !== img.width || canvas.height !== img.height) {
        canvas.width = img.width;
        canvas.height = img.height;
      }
      ctx.drawImage(img, 0, 0);
      visible = id;
      stage.dataset.visible = id;
      canvas.hidden = false;
      poster.hidden = true;
    }
    if (memory.has(id)) draw(memory.get(id));
    else
      decode(key, n)
        .then(draw)
        .catch(() => {
          if (wanted === id) toast("这格画面没有读到，请重试");
        });
  }
  function warm(n, dir = 1) {
    for (let j = 1; j <= 4; j++) prepare("frames", n + j * dir);
  }
  function seconds(i) {
    const n = Math.floor(i / frameRate);
    return String(Math.floor(n / 60)).padStart(2, "0") + ":" + String(n % 60).padStart(2, "0");
  }
  // The wave is entirely local. Creating the context waits for a deliberate gesture.
  let audioOn = !!pcm64,
    ac = null,
    buffer = null,
    reversed = null,
    soundPromise = null,
    source = null,
    voice = 0;
  const Context = window.AudioContext || window.webkitAudioContext;
  const audioButton = $("audio");
  audioButton.hidden = !(pcm64 && Context);
  function volumeState() {
    audioButton.setAttribute("aria-pressed", String(audioOn));
    use(audioButton, audioOn ? "volume" : "quiet");
    label(audioButton, audioOn ? "关闭声音" : "开启声音");
  }
  function awaken() {
    if (!Context || !audioOn || (!pcm64 && !ac)) return;
    try {
      if (!ac) ac = new Context();
      if (ac.state === "suspended") ac.resume().catch(() => {});
      if (!soundPromise) {
        soundPromise = ac
          .decodeAudioData(bytes(pcm64).buffer)
          .then((x) => {
            buffer = x;
            pcm64 = "";
            return true;
          })
          .catch(() => {
            audioOn = false;
            volumeState();
            return false;
          });
      }
    } catch {
      audioOn = false;
      volumeState();
    }
  }
  function hush() {
    ++voice;
    if (!source) return;
    const { node, gain } = source;
    source = null;
    const now = ac.currentTime;
    try {
      gain.gain.cancelScheduledValues(now);
      gain.gain.setTargetAtTime(0, now, 0.006);
      node.stop(now + 0.031);
    } catch {}
  }
  function reverseWave() {
    if (reversed) return reversed;
    reversed = ac.createBuffer(buffer.numberOfChannels, buffer.length, buffer.sampleRate);
    for (let c = 0; c < buffer.numberOfChannels; c++) {
      const dest = reversed.getChannelData(c);
      dest.set(buffer.getChannelData(c));
      dest.reverse();
    }
    return reversed;
  }
  async function speak(a, b, speed = 1, volume = 1, when = performance.now()) {
    hush();
    if (!audioOn) return;
    awaken();
    const request = voice;
    if (!ac || !soundPromise || !(await soundPromise) || request !== voice || !audioOn) return;
    const sign = b >= a ? 1 : -1;
    const late = (Math.max(0, performance.now() - when) / 1000) * speed;
    const span = (Math.abs(a - b) + 1) / frameRate - late;
    if (span < 0.008) return;
    const start = (sign === 1 ? a : last - a) / frameRate + late;
    const node = ac.createBufferSource(),
      gain = ac.createGain();
    node.buffer = sign === 1 ? buffer : reverseWave();
    node.playbackRate.value = speed;
    const now = ac.currentTime;
    gain.gain.setValueAtTime(0, now);
    gain.gain.linearRampToValueAtTime(volume, now + Math.min(0.012, (span * 0.21) / speed));
    gain.gain.setValueAtTime(volume, now + Math.max(0.005, span / speed - 0.028));
    gain.gain.linearRampToValueAtTime(0, now + span / speed);
    node.connect(gain);
    gain.connect(ac.destination);
    node.onended = () => {
      node.disconnect();
      gain.disconnect();
      if (source?.node === node) source = null;
    };
    node.start(now, start, span);
    source = { node, gain };
  }
  function resumeSound() {
    if (playing?.time != null) speak(playing.a, playing.b, playing.speed, 1, playing.time);
  }
  audioButton.onclick = () => {
    audioOn = !audioOn;
    volumeState();
    if (!audioOn) hush();
    else {
      awaken();
      if (playing) resumeSound();
      else speak(steps[0].hit - 1, steps[0].hit + 1, 1, 0.68);
    }
  };
  volumeState();
  function skin(i) {
    const ix = views.findIndex((a) => a.pose === i);
    house.dataset.time = ix;
    let light = "sun";
    for (const scene of views) {
      if (scene.from != null && i >= scene.from) light = scene.icon;
    }
    if (ix >= 0) light = views[ix].icon;
    document.body.classList.toggle("night", light === "moon");
    document.body.classList.toggle("dusk", light === "sunset");
    Array.from($("looks").children).forEach((el, j) => el.setAttribute("aria-pressed", String(j === ix)));
  }
  function which(i) {
    const j = steps.findIndex((s) => s.end > i);
    return j < 0 ? steps.length - 1 : j;
  }
  function home(j) {
    return j ? steps[j - 1].end : 0;
  }
  function progress() {
    const j = which(pose),
      t = pose === last ? total : pose,
      part = steps[j].name;
    scrub.value = pose;
    scrub.setAttribute("aria-valuetext", seconds(t) + "，" + part);
    scrub.parentNode.style.setProperty(
      "--done",
      "calc(" + (100 * pose) / last + "% + " + (9.5 - (19 * pose) / last) + "px)",
    );
    $("position").textContent = seconds(t) + " / " + seconds(total);
    const exact = views.find((v) => v.pose === pose);
    $("phase").textContent =
      !playing && exact
        ? exact.name
        : pose === last
          ? "谢幕"
          : String(j + 1).padStart(2, "0") + "　" + part;
    stage.dataset.pose = pose;
    house.dataset.pose = pose;
    skin(pose);
    if (mode === "make") {
      for (const [j, b] of Array.from($("steps").children).entries()) {
        b.style.setProperty("--n", 100 * clamp((pose - home(j)) / (steps[j].end - home(j))) + "%");
      }
    }
  }
  function seek(i) {
    const f = clamp(Math.round(i), 0, last);
    pose = f;
    show("frames", f);
    progress();
  }
  function currentReel() {
    if (view < 0) return "";
    const reel = view === 0 ? "day" : view === views.length - 1 ? "night" : "dusk";
    return reel && reels[reel].length ? reel : "";
  }
  function spin(x) {
    const key = currentReel();
    if (!key) return;
    const max = (reels[key].length - 1) / 2;
    const dx = clamp(Math.round(x), -max, max);
    const delta = dx - angle;
    angle = dx;
    if (!angle) show("frames", pose);
    else show(key, max + angle);
    for (const i of [1, -1, 2, -2]) prepare(key, max + angle + (delta < 0 ? -1 : 1) * i);
    $("centre").hidden = !angle;
    $("angle").hidden = !angle;
    $("angle").textContent =
      (angle > 0 ? "右 " : "左 ") + Math.round((Math.abs(angle) * (book.arc || 28)) / max) + "°";
    house.dataset.angle = String(angle);
  }
  function neutral() {
    angle = 0;
    $("angle").hidden = true;
    $("centre").hidden = true;
    house.dataset.angle = "0";
  }
  function clearView() {
    view = -1;
    neutral();
  }
  function focusable() {
    const turning = mode === "watch" && !!currentReel() && !playing;
    stage.dataset.pan = turning ? "on" : "off";
    if (mode === "watch") {
      const toggled = playing && playing.dir === 1,
        back = playing && playing.dir < 0;
      if (toggled) stateButton(play, "pause", "暂停");
      else if (mainState === "cover") stateButton(play, "play", "播放定格");
      else if (pose === last) stateButton(play, "reset", "再看一次");
      else stateButton(play, "play", pose === 0 ? "开始播放" : "继续");
      use($("rewind"), back ? "pause" : "reverse");
      $("rewind").setAttribute("aria-pressed", String(!!back));
      label($("rewind"), back ? "暂停倒放" : "从这里倒放");
      const info = playing
        ? "轻点画面暂停，也可以拖动进度条"
        : turning
          ? reels.detail.length
            ? "左右拖动转一转，轻点景物看特写"
            : "左右拖动，换个角度看"
          : view >= 0 && reels.detail.length
            ? "轻点景物看特写，或拖动画面逐帧看"
            : mainState === "cover"
              ? "轻点画面放映，或从一团泥开始"
              : "拖动时间轴逐帧看，轻点画面" + (pose === last ? "重播" : "继续");
      note(info, turning ? "pan" : null);
      stage.setAttribute("aria-label", book.alt + " " + info);
    }
    house.dataset.playing = playing ? "yes" : "no";
  }
  function display(next) {
    mode = next;
    house.dataset.mode = mode;
    for (const name of ["watch", "make", "detail"]) $(name).hidden = name !== mode;
    $("exit").hidden = next === "watch";
    $("caption").hidden = next !== "detail";
    guide.hidden = true;
    $("message").hidden = true;
    neutral();
  }
  function stop() {
    if (playing) cancelAnimationFrame(playing.raf);
    playing = null;
    cancelAnimationFrame(holdFrame);
    holdFrame = 0;
    hush();
    focusable();
  }
  function select(j) {
    clearPointers();
    stop();
    display("watch");
    view = j;
    mainState = "cover";
    seek(views[j].pose);
    focusable();
    const reel = currentReel();
    if (reel) {
      const half = (reels[reel].length - 1) / 2;
      prepare(reel, half - 1);
      prepare(reel, half + 1);
    }
    if (reels.detail.length) prepare("detail", book.defaultDetail || 0);
  }
  function run(a, b, speed = 1, finish = null) {
    stop();
    const direction = b >= a ? 1 : -1;
    const p = { a, b, speed, dir: direction, time: null, raf: 0, finish };
    playing = p;
    seek(a);
    focusable();
    warm(a, direction);
    awaken();
    const tick = (now) => {
      if (playing !== p) return;
      const n = Math.max(0, Math.floor(((now - p.time) * frameRate * speed) / 1000));
      if (n > Math.abs(b - a)) {
        playing = null;
        if (pose !== b) seek(b);
        if (finish) finish();
        else {
          mainState = "paused";
          progress();
          focusable();
        }
        return;
      }
      const idx = a + n * direction;
      if (idx !== pose) {
        seek(idx);
        warm(idx, direction);
      }
      p.raf = requestAnimationFrame(tick);
    };
    // On a cold start the first audio decode can take two whole poses.
    // Hold the first pose until audio is ready, without blocking a silent browser.
    const begin = () => {
      if (playing !== p || p.time != null) return;
      if (direction < 0 && audioOn && buffer) reverseWave();
      p.time = performance.now();
      speak(a, b, speed, 1, p.time);
      p.raf = requestAnimationFrame(tick);
    };
    if (audioOn && soundPromise && !buffer) {
      const fallback = setTimeout(begin, 340);
      soundPromise.then(() => {
        clearTimeout(fallback);
        begin();
      });
    } else begin();
  }
  function movie(dir = 1) {
    clearPointers();
    if (playing && playing.dir === dir) {
      stop();
      progress();
      return;
    }
    const init = dir > 0 ? (mainState === "cover" || pose === last ? 0 : pose) : pose === 0 ? last : pose;
    mainState = "paused";
    clearView();
    run(init, dir > 0 ? last : 0);
  }
  play.onclick = () => movie();
  $("rewind").onclick = () => movie(-1);
  $("centre").onclick = () => spin(0);
  scrub.max = last;
  function scrubTo(n) {
    stop();
    clearView();
    mainState = "paused";
    seek(n);
    const match = views.findIndex((v) => v.pose === pose);
    if (match >= 0) view = match;
    focusable();
  }
  scrub.addEventListener("input", () => scrubTo(Number(scrub.value)));
  scrub.addEventListener("pointerdown", () => {
    if (playing) stop();
  });
  for (const st of steps.slice(0, -1)) {
    const mark = document.createElement("i");
    mark.style.left = (st.end / last) * 100 + "%";
    scrub.previousElementSibling.append(mark);
  }
  views.forEach((v, j) => {
    const b = document.createElement("button");
    b.innerHTML = ico(v.icon);
    b.append(document.createTextNode(v.name));
    b.dataset.view = v.icon;
    b.onclick = () => select(j);
    b.setAttribute("aria-pressed", "false");
    $("looks").append(b);
  });

  // A guide belongs to a real gesture. The scale of the stage determines the distance.
  const drawing = {
    roll: '<path class="guide-line" d="M60 18V98"/><path d="m47 85 13 14 13-14"/><circle class="seed" cx="60" cy="20" r="8"/>',
    lift: '<path class="guide-line" d="M60 103V22"/><path d="M47 35 60 21l13 14"/><circle class="seed" cx="60" cy="101" r="8"/>',
    coil: '<path class="guide-line" d="M59 63c4 15 27 7 21-9-10-27-54-18-51 15 4 44 72 37 76-5 2-29-21-53-53-51"/><path d="m64 4-14 9 15 9"/><circle class="seed" cx="59" cy="63" r="7"/>',
    pinch:
      '<path class="guide-line" d="m6 60h38m68 0H75"/><path d="m34 50 11 10-11 10m52-20L75 60l11 10"/><circle class="seed" cx="6" cy="60" r="7"/><circle class="seed" cx="114" cy="60" r="7"/>',
    stamp:
      '<circle class="ring" cx="60" cy="60" r="36"/><circle class="guide-line" cx="60" cy="60" r="26"/><circle class="seed" cx="60" cy="60" r="9"/>',
    wind: '<path class="guide-line" d="M60 19a41 41 0 1 1-26 9"/><path d="m27 43 8-16-18 1"/><circle class="seed" cx="60" cy="19" r="7"/>',
    spark:
      '<circle class="ring" cx="60" cy="60" r="29"/><circle class="guide-line" cx="60" cy="60" r="41"/>',
  };
  drawing.float = drawing.lift;
  function coach() {
    if (mode !== "make") return;
    const st = steps[chapter],
      k = chapter + 1;
    if (!st) return;
    house.dataset.step = k;
    $("number").textContent = k + " / " + steps.length + "　" + st.name;
    $("task").textContent = st.tip;
    stage.setAttribute("aria-label", st.tip + "，也可轻点完成");
    $("undo").disabled = pose <= 0;
    stateButton(
      $("doit"),
      playing ? "pause" : "play",
      playing ? "暂停" : pose > home(chapter) ? "继续" : "演示这步",
    );
    note(playing ? "轻点画面暂停" : "照着提示动手，或轻点画面自动完成这一步", "hand");
    for (const [j, b] of Array.from($("steps").children).entries()) {
      b.classList.toggle("here", j === chapter);
      if (j === chapter) b.setAttribute("aria-current", "step");
      else b.removeAttribute("aria-current");
    }
    guide.hidden = !!playing;
    if (!playing) {
      guide.dataset.action = st.action;
      guide.style.cssText = "left:" + st.xy[0] * 100 + "%;top:" + st.xy[1] * 100 + "%;--seed:" + st.color;
      guide.innerHTML = '<svg viewBox="0 0 120 120" class="trace">' + drawing[st.action] + "</svg>";
    }
  }
  function startAt(j) {
    clearPointers();
    stop();
    clearView();
    mainState = "paused";
    display("make");
    chapter = clamp(j, 0, steps.length - 1);
    seek(home(chapter));
    focusable();
    coach();
    warm(pose);
  }
  function landed() {
    clearPointers();
    if (chapter >= steps.length - 1) {
      display("watch");
      mainState = "paused";
      pose = last;
      clearView();
      seek(last);
      focusable();
      toast(book.finish || "捏好啦！", 2220);
      $("spoken").textContent = "全部完成";
      play.focus({ preventScroll: true });
      return;
    }
    chapter++;
    seek(home(chapter));
    focusable();
    coach();
    warm(pose);
  }
  function finishStep() {
    if (mode !== "make") return;
    clearPointers();
    if (playing) {
      stop();
      coach();
      return;
    }
    const toward = steps[chapter].end;
    if (pose >= toward) {
      landed();
      return;
    }
    run(pose, toward, 1, landed);
    coach();
    $("undo").disabled = false;
  }
  function undoStep() {
    if (playing || pose > home(chapter)) startAt(chapter);
    else if (chapter > 0) startAt(chapter - 1);
  }
  steps.forEach((st, i) => {
    let b = document.createElement("button");
    b.style.setProperty("--tone", st.color);
    label(b, "第 " + (i + 1) + " 步 · " + st.name);
    b.onclick = () => startAt(i);
    $("steps").append(b);
  });
  $("start").onclick = () => {
    awaken();
    startAt(0);
    stage.focus({ preventScroll: true });
  };
  $("doit").onclick = finishStep;
  $("undo").onclick = undoStep;

  function pick(x, y) {
    const scene = views[view];
    if (!scene || !reels.detail.length) return -1;
    const reel = currentReel();
    const u = reel ? angle / (reels[reel].length - 1) + 0.5 : 0.5;
    let hit = -1,
      closest = 1;
    for (const [id, rx, ry, ...pairs] of scene.targets || []) {
      const t = u * (pairs.length - 1),
        i = Math.floor(t);
      const p = pairs[i],
        q = pairs[i + 1] || p;
      const dx = (x - p[0] - (q[0] - p[0]) * (t - i)) / rx;
      const dy = (y - p[1] - (q[1] - p[1]) * (t - i)) / ry;
      const length = dx * dx + dy * dy;
      if (length < closest) {
        closest = length;
        hit = id;
      }
    }
    if (hit !== -1) return hit;
    const fixed = (book.map || []).find((b) => x >= b[0] && y >= b[1] && x <= b[2] && y <= b[3]);
    return fixed?.[4] ?? -1;
  }
  function currentDetail() {
    if (view >= 0) return views[view].defaultDetail ?? book.defaultDetail ?? 0;
    let subject = book.defaultDetail ?? 0;
    for (const [start, pick] of book.cuts || []) {
      if (start > pose) break;
      subject = pick;
    }
    return subject;
  }
  stage.addEventListener("pointermove", (e) => {
    if (!hover || mode !== "watch" || view < 0 || playing || drag || e.pointerType === "touch") return;
    const r = stage.getBoundingClientRect();
    const n = pick((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
    $("phase").textContent = views[view].name + (n >= 0 ? "  ·  " + book.details[n][0] : "");
  });
  stage.addEventListener("pointerleave", () => {
    if (mode === "watch" && view >= 0 && !playing) $("phase").textContent = views[view].name;
  });
  function openDetail(n) {
    if (!reels.detail.length) return;
    clearPointers();
    if (mode !== "detail") {
      backdrop = { view, angle, pose, mainState };
      stop();
      display("detail");
      view = -1;
      stage.dataset.pan = "off";
    }
    detail = (n + reels.detail.length) % reels.detail.length;
    if (!$("samples").children.length) {
      for (let j = 0; j < reels.detail.length; j++) {
        const b = document.createElement("button"),
          im = new Image();
        im.alt = "";
        im.draggable = false;
        im.decoding = "async";
        im.src = "data:image/webp;base64," + (reels.thumb[j] || reels.detail[j]);
        label(b, book.details[j][0]);
        b.append(im);
        b.onclick = () => openDetail(j);
        $("samples").append(b);
      }
    }
    const [title, caption] = book.details[detail];
    house.dataset.detail = detail;
    $("caption").hidden = false;
    $("caption").children[0].textContent = title;
    $("caption").children[1].textContent = caption;
    $("spoken").textContent = title + "。" + caption;
    stage.setAttribute("aria-label", title + "，点按看下一张特写");
    note(detail + 1 + " / " + book.details.length + "　轻点或左右滑动换图，点「退出」返回", "pan");
    for (const [i, b] of Array.from($("samples").children).entries()) {
      b.setAttribute("aria-pressed", String(i === detail));
      if (i === detail) {
        const rail = $("samples");
        const y =
          b.getBoundingClientRect().top -
          rail.getBoundingClientRect().top +
          rail.scrollTop +
          b.offsetHeight / 2 -
          rail.clientHeight / 2;
        const x =
          b.getBoundingClientRect().left -
          rail.getBoundingClientRect().left +
          rail.scrollLeft +
          b.offsetWidth / 2 -
          rail.clientWidth / 2;
        rail.scrollTo({ left: x, top: y, behavior: reduced ? "instant" : "smooth" });
      }
    }
    show("detail", detail);
    prepare("detail", detail + 1);
    prepare("detail", detail - 1);
  }
  function closeMode() {
    clearPointers();
    stop();
    if (mode === "detail" && backdrop) {
      const saved = backdrop;
      backdrop = null;
      display("watch");
      view = saved.view;
      mainState = saved.mainState;
      seek(saved.pose);
      if (saved.angle) spin(saved.angle);
      focusable();
    } else select(0);
    stage.focus({ preventScroll: true });
  }
  $("exit").onclick = closeMode;
  $("inspect").hidden = !reels.detail.length;
  $("inspect").onclick = () => openDetail(currentDetail());
  $("prev").onclick = () => openDetail(detail - 1);
  $("next").onclick = () => openDetail(detail + 1);

  const active = new Map();
  let drag = null;
  function clearPointers() {
    cancelAnimationFrame(holdFrame);
    holdFrame = 0;
    for (const id of active.keys()) {
      if (stage.hasPointerCapture(id)) stage.releasePointerCapture(id);
    }
    drag = null;
    active.clear();
    stage.dataset.grip = "";
  }
  function gap() {
    const [a, b] = [...active.values()];
    return !b ? 0 : Math.hypot(a.x - b.x, a.y - b.y);
  }
  function down(e) {
    if ((e.pointerType === "mouse" && e.button !== 0) || active.size >= 2) return;
    wake();
    awaken();
    if (playing) {
      stop();
      if (mode === "make") coach();
      return;
    }
    e.preventDefault();
    stage.focus({ preventScroll: true });
    stage.setPointerCapture(e.pointerId);
    active.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (drag) {
      if (active.size === 2) {
        drag.spread = gap();
        drag.two = true;
      }
      return;
    }
    const r = stage.getBoundingClientRect(),
      st = steps[chapter] || steps[0];
    const x = e.clientX,
      y = e.clientY,
      cx = r.left + st.xy[0] * r.width,
      cy = r.top + st.xy[1] * r.height;
    drag = {
      x,
      y,
      r,
      cx,
      cy,
      st,
      pointer: e.pointerId,
      time: performance.now(),
      pose,
      angle,
      motion: 0,
      two: false,
      moved: false,
      hit: false,
      theta: Math.atan2(y - cy, x - cx),
      reported: 0,
    };
    stage.dataset.grip = mode === "make" ? "press" : "on";
    if (mode === "make" && st.action === "stamp") {
      const start = drag.time;
      const linger = (now) => {
        if (!drag) return;
        // Hold at maximum compression. Only releasing lifts the tool.
        if (now - start > 145 && pose < st.hit) {
          const span = st.end - home(chapter);
          const fraction = Math.min((st.hit - drag.pose) / span, (now - start - 145) / 1360);
          advance(fraction);
        }
        if (pose === st.hit) {
          stage.dataset.grip = "landed";
          guide.hidden = true;
          $("task").textContent = st.release || "松手，看看压痕";
          note("保持按压可以停在这一格", "hand");
        } else if (drag && pose < st.hit) holdFrame = requestAnimationFrame(linger);
      };
      holdFrame = requestAnimationFrame(linger);
    }
  }
  function advance(amount) {
    const { st } = drag;
    const v = clamp(Math.round(drag.pose + amount * (st.end - home(chapter))), home(chapter), st.end);
    if (v === pose) return;
    guide.hidden = true;
    if (pose < st.hit && v >= st.hit && !drag.hit) {
      drag.hit = true;
      speak(Math.max(home(chapter), st.hit - 1), st.action === "stamp" ? st.hit : Math.min(st.end, st.hit + 3), 1, 0.82);
    } else if (!drag.hit && performance.now() - drag.reported > 174) {
      drag.reported = performance.now();
      speak(v, Math.min(v + 1, last), 1, 0.457);
    }
    $("undo").disabled = false;
    seek(v);
    warm(v);
  }
  function move(e) {
    if (!drag || !active.has(e.pointerId)) return;
    active.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const g = drag,
      dx = e.clientX - g.x,
      dy = e.clientY - g.y;
    if (!g.two && e.pointerId !== g.pointer) return;
    if (!g.two && Math.hypot(dx, dy) < 5 && !g.moved) return;
    g.moved = true;
    if (mode === "watch") {
      const key = currentReel();
      if (key && !g.two) spin(g.angle - (dx / g.r.width) * (reels[key].length - 1) * 1.36);
      else if (!key && !g.two && Math.abs(dx) > 5) {
        mainState = "paused";
        clearView();
        seek(g.pose + (dx / g.r.width) * last);
        focusable();
      }
      return;
    }
    if (mode !== "make") return;
    const h = g.r.height;
    switch (g.st.action) {
      case "roll":
        advance(dy / (h * 0.366));
        break;
      case "lift":
      case "float":
        advance(-dy / (h * 0.367));
        break;
      case "pinch":
        if (g.two && g.spread) {
          advance((g.spread - gap()) / Math.min(g.spread * 0.73, h * 0.319));
        } else advance(Math.max(-dy / (h * 0.298), Math.abs(dx) / (h * 0.244)));
        break;
      case "coil":
      case "wind": {
        const ax = e.clientX - g.cx,
          ay = e.clientY - g.cy;
        const rad = Math.hypot(ax, ay);
        if (rad < h * 0.032) break;
        const a = Math.atan2(ay, ax),
          dt = a - g.theta;
        g.theta = a;
        g.motion += Math.atan2(Math.sin(dt), Math.cos(dt));
        advance(Math.abs(g.motion) / (Math.PI * 1.74));
        break;
      }
    }
  }
  function up(e, cancel = false) {
    if (!active.has(e.pointerId) || !drag) return;
    active.delete(e.pointerId);
    if (active.size && drag.two) return;
    const g = drag,
      dx = e.clientX - g.x,
      dy = e.clientY - g.y;
    const tap = !g.two && !g.moved && Math.hypot(dx, dy) < 10;
    clearPointers();
    if (cancel) {
      if (mode === "make") coach();
      return;
    }
    if (mode === "detail") {
      if (tap || Math.abs(dx) > 21) openDetail(detail + (dx > 21 ? -1 : 1));
      return;
    }
    if (mode === "watch") {
      if (tap) {
        if (view >= 0 && reels.detail.length) {
          const x = (g.x - g.r.left) / g.r.width,
            y = (g.y - g.r.top) / g.r.height;
          const n = pick(x, y);
          openDetail(n < 0 ? currentDetail() : n);
        } else movie();
      }
      return;
    }
    const ratio = (pose - home(chapter)) / (g.st.end - home(chapter));
    const stamping = g.st.action === "stamp";
    if (stamping && pose >= g.st.hit) {
      if (pose === g.st.hit && pose < g.st.end) seek(pose + 1);
      finishStep();
    } else if ((tap && (!stamping || performance.now() - g.time < 270)) ||
               (!stamping && ratio >= 0.67) || g.st.action === "spark") {
      if (pose === g.st.end) landed();
      else finishStep();
    } else {
      coach();
      note("接着做，或轻点画面完成这一步", "hand");
    }
  }
  stage.addEventListener("pointerdown", down);
  stage.addEventListener("pointermove", move);
  stage.addEventListener("pointerup", (e) => up(e, false));
  stage.addEventListener("pointercancel", (e) => up(e, true));
  stage.addEventListener("lostpointercapture", (e) => up(e, true));
  stage.addEventListener("contextmenu", (e) => e.preventDefault());
  stage.addEventListener("click", (e) => {
    if (e.detail !== 0 || e.pointerType) return;
    if (mode === "watch") {
      if (playing) {
        stop();
        return;
      }
      movie();
    } else if (mode === "make") finishStep();
    else openDetail(detail + 1);
  });

  const fullExit = document.createElement("button");
  fullExit.className = "iconbtn";
  fullExit.id = "immersiveExit";
  fullExit.hidden = true;
  fullExit.innerHTML = ico("exit");
  label(fullExit, "退出全屏");
  document.body.append(fullExit);
  function wake() {
    clearTimeout(wake.timer);
    document.body.classList.remove("away");
    if (isProjecting && mode !== "make")
      wake.timer = setTimeout(() => {
        if (isProjecting && !drag && mode !== "make" && !$("manual").open) {
          document.body.classList.add("away");
        }
      }, 2850);
  }
  function project(on) {
    isProjecting = on;
    document.body.classList.toggle("projecting", on);
    fullExit.hidden = !on;
    wake();
  }
  async function fullscreen() {
    if (isProjecting) {
      if (document.fullscreenElement)
        try {
          await document.exitFullscreen();
        } catch {}
      project(false);
      return;
    }
    project(true);
    if (document.documentElement.requestFullscreen) {
      try {
        await document.documentElement.requestFullscreen();
      } catch {
        /* CSS projection on embedded browsers. */
      }
    }
  }
  document.addEventListener("fullscreenchange", () => project(!!document.fullscreenElement));
  $("full").onclick = fullscreen;
  fullExit.onclick = fullscreen;
  for (const type of ["pointermove", "pointerdown", "focusin", "keydown"])
    window.addEventListener(type, wake, { passive: true });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      clearPointers();
      stop();
      if (mode === "make") coach();
    }
  });
  const manual = $("manual");
  const rules = [
    ["看定格", "点「播放定格」从第一格放映。拖动时间轴随时停下，回转箭头可以倒放。"],
    ["亲手捏", "跟着提示做动作。每一步也能轻点画面自动完成。点彩色进度条可以回到某一步。"],
    ...(reels.day.length
      ? [
          [
            "转一转",
            "选择" +
              views
                .filter(
                  (v, j) => j === 0 || (j === views.length - 1 ? reels.night.length : reels.dusk.length),
                )
                .map((v) => "「" + v.name + "」")
                .join("或") +
              "，左右拖动画面。点「回正」回到正面。",
          ],
        ]
      : []),
    ...(reels.detail.length
      ? [["看特写", "轻点场景里的景物或「看特写」。左右滑动切换，退出后回到刚刚的画面。"]]
      : []),
    [
      "快捷键",
      "空格播放或暂停，← → 逐格，R 倒放，" +
        (reels.day.length ? "Shift + ← → 转动，" : "") +
        (audioButton.hidden ? "" : "M 开关声音，") +
        "F 全屏，Esc 返回。",
    ],
  ];
  for (const [a, b] of rules) {
    const row = document.createElement("div"),
      h = document.createElement("b"),
      p = document.createElement("span");
    h.textContent = a;
    p.textContent = b;
    row.append(h, p);
    $("rules").append(row);
  }
  function help() {
    if (manual.open) {
      manual.close();
      return;
    }
    clearPointers();
    stop();
    if (mode === "make") coach();
    manual.showModal();
  }
  $("help").onclick = help;
  $("shut").onclick = $("ok").onclick = () => manual.close();
  manual.addEventListener("click", (e) => {
    if (e.target === manual) {
      const r = manual.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
        manual.close();
    }
  });
  window.addEventListener("keydown", (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey || manual.open) return;
    const k = e.key.toLowerCase();
    if (e.key === "Escape") {
      if (isProjecting) fullscreen();
      else if (mode !== "watch") closeMode();
      else if (angle) spin(0);
      else stop();
      e.preventDefault();
      return;
    }
    if (k === "m" && !audioButton.hidden) {
      e.preventDefault();
      audioButton.click();
      return;
    }
    if (k === "f") {
      e.preventDefault();
      fullscreen();
      return;
    }
    if (k === "?" || k === "h") {
      e.preventDefault();
      help();
      return;
    }
    if (e.target === scrub && ["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
    if (e.key === " " || e.key === "Enter") {
      if (e.target.closest("button")) return;
      e.preventDefault();
      if (e.repeat) return;
      if (mode === "make") finishStep();
      else if (mode === "detail") openDetail(detail + 1);
      else if (playing) stop();
      else movie();
      return;
    }
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      e.preventDefault();
      const dir = e.key === "ArrowLeft" ? -1 : 1;
      if (mode === "detail") openDetail(detail + dir);
      else if (mode === "make") {
        if (dir === 1) finishStep();
        else undoStep();
      } else if (e.shiftKey && currentReel()) spin(angle + dir);
      else scrubTo(pose + dir);
      return;
    }
    if (mode === "watch") {
      if (e.key === "Home" || e.key === "End") {
        e.preventDefault();
        scrubTo(e.key === "Home" ? 0 : last);
      }
      if (k === "r") {
        e.preventDefault();
        movie(-1);
      }
    }
  });
  if (!poster.complete)
    poster.addEventListener("load", () => (poster.dataset.ready = "yes"), { once: true });
  select(0);
  prepare("frames", 0);
  prepare("frames", 1);
  house.dataset.ready = "yes";
})();
