// DrOS website: the live boot screen on the home page, and the download details.
(function () {
  "use strict";
  var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // A tiny deterministic hash, the same one the real boot screen uses for its stars.
  function rnd(n) { var v = Math.abs(Math.sin(n * 12.9898 + 78.233) * 43758.5453); return v - Math.floor(v); }

  // ---- the sky: twinkling stars and an occasional shooting star ----
  var sky = document.querySelector(".sky");
  if (sky) {
    var ctx = sky.getContext("2d"), W = 0, H = 0, dpr = 1, stars = [];
    var resize = function () {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = sky.clientWidth; H = sky.clientHeight;
      sky.width = W * dpr; sky.height = H * dpr;
      var n = Math.round(Math.min(140, (W * H) / 9000));
      stars = [];
      for (var i = 0; i < n; i++) stars.push({
        x: rnd(i * 4 + 2) * W, y: rnd(i * 4 + 3) * H,
        r: 0.5 + rnd(i * 4 + 1) * 1.6, sp: 0.02 + rnd(i * 4 + 4) * 0.05, ph: rnd(i * 4 + 5) * 6.28,
        big: rnd(i * 7 + 9) > 0.9
      });
    };
    var sparkle = function (x, y, s, a) {
      ctx.globalAlpha = a; ctx.beginPath();
      ctx.moveTo(x, y - s); ctx.lineTo(x + s * 0.24, y - s * 0.24); ctx.lineTo(x + s, y); ctx.lineTo(x + s * 0.24, y + s * 0.24);
      ctx.lineTo(x, y + s); ctx.lineTo(x - s * 0.24, y + s * 0.24); ctx.lineTo(x - s, y); ctx.lineTo(x - s * 0.24, y - s * 0.24);
      ctx.closePath(); ctx.fill();
    };
    var drawSky = function (frame) {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = "#ffffff";
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i], tw = 0.5 + 0.5 * Math.sin(frame * s.sp + s.ph), a = 0.15 + 0.85 * tw * tw;
        if (s.big) sparkle(s.x, s.y, 2.5 + s.r * 2.2, a);
        else { ctx.globalAlpha = a; ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.283); ctx.fill(); }
      }
      // shooting star every 260 frames, as on the boot screen
      var k = frame % 260;
      if (frame > 90 && k < 46) {
        var seed = Math.floor(frame / 260), f = k / 46;
        var x0 = W * (0.05 + rnd(seed + 0.5) * 0.55), y0 = H * (0.02 + rnd(seed + 0.7) * 0.2);
        var t = f * Math.min(520, W * 0.5), ang = 0.42;
        var x = x0 + t * Math.cos(ang), y = y0 + t * Math.sin(ang), len = 120;
        var g = ctx.createLinearGradient(x - len * Math.cos(ang), y - len * Math.sin(ang), x, y);
        g.addColorStop(0, "rgba(143,235,255,0)"); g.addColorStop(1, "rgba(233,255,208,0.95)");
        ctx.globalAlpha = Math.sin(f * Math.PI); ctx.strokeStyle = g; ctx.lineWidth = 2; ctx.lineCap = "round";
        ctx.beginPath(); ctx.moveTo(x - len * Math.cos(ang), y - len * Math.sin(ang)); ctx.lineTo(x, y); ctx.stroke();
      }
      ctx.globalAlpha = 1;
    };
    resize();
    window.addEventListener("resize", resize);

    // ---- the logo's moon in orbit, and the XP-style loading bar ----
    var moon = document.querySelector(".orbit .moon");
    var blocks = document.querySelectorAll(".bar i");
    var bar = document.querySelector(".bar");
    var ROT = -16 * Math.PI / 180, COSR = Math.cos(ROT), SINR = Math.sin(ROT);
    // where the moon sits in the static logo (38 degrees along the orbit)
    var a0 = 38 * Math.PI / 180;
    var mx0 = 50 + 44 * Math.cos(a0) * COSR - 13 * Math.sin(a0) * SINR;
    var my0 = 53 + 44 * Math.cos(a0) * SINR + 13 * Math.sin(a0) * COSR;

    var placeMoon = function (frame) {
      var a = a0 + frame * 0.035;
      var ex = 44 * Math.cos(a), ey = 13 * Math.sin(a);
      var ux = 50 + ex * COSR - ey * SINR, uy = 53 + ex * SINR + ey * COSR;
      moon.style.transform = "translate(" + (ux - mx0).toFixed(2) + "%," + (uy - my0).toFixed(2) + "%)";
      // behind the crystal only on the far side and over the crystal itself
      moon.classList.toggle("behind", Math.sin(a) < 0 && ux > 19 && ux < 81);
    };
    var placeBlocks = function (frame) {
      var TW = bar.clientWidth, BW = 16, step = BW + 4, span = TW + BW, pos = frame * 1.6;
      for (var i = 0; i < blocks.length; i++) {
        var x = ((pos - i * step) % span + span) % span - BW;
        blocks[i].style.transform = "translateX(" + x.toFixed(1) + "px)";
      }
    };

    if (still) { drawSky(120); }
    else {
      var start = performance.now(), visible = true;
      new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }).observe(sky);
      var tick = function (now) {
        if (visible && !document.hidden) {
          var frame = (now - start) / (1000 / 60);   // the boot screen runs at 60 frames a second
          drawSky(frame);
          if (moon) placeMoon(frame);
          if (bar) placeBlocks(frame);
        }
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }
  }

  // ---- download page: fill in the latest release, if there is one ----
  var get = document.querySelector("[data-release]");
  if (get) {
    fetch("/release.json", { cache: "no-cache" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (rel) {
        var gb = (rel.size_bytes / 1e9).toFixed(1);
        get.querySelector("[data-version]").textContent = "DrOS " + rel.version;
        get.querySelector("[data-meta]").textContent =
          "For 64-bit PCs. " + gb + " GB, released " +
          new Date(rel.date + "T12:00:00Z").toLocaleDateString(undefined, { year: "numeric", month: "long", day: "numeric" }) + ".";
        var btn = get.querySelector("[data-download]");
        btn.href = rel.download;
        btn.removeAttribute("aria-disabled");
        btn.innerHTML = "Download DrOS <small>(" + gb + " GB)</small>";
        get.querySelector("[data-sha]").textContent = rel.sha256;
        get.querySelector("[data-sha-link]").href = rel.sha256_url;
        get.querySelector("[data-sig-link]").href = rel.sig_url;
        get.querySelector("[data-all]").href = rel.all_releases;
        document.querySelectorAll("[data-iso-name]").forEach(function (el) { el.textContent = rel.iso; });
        get.classList.add("ready");
      })
      .catch(function () { /* no release yet: the page already says so */ });
  }
})();
