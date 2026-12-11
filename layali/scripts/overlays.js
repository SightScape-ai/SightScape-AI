// Renders transparent 1080x1920 PNG text cards for the Layali New Year reels.
const { chromium } = require('playwright');
const fs = require('fs');
const A = '/home/user/SightScape-AI/drift-vertical/assets/';
const OUT = '/home/user/SightScape-AI/layali/overlays/';
const logo = fs.readFileSync(A + 'logo.svg', 'utf8');
const F = (f) => 'data:font/ttf;base64,' + fs.readFileSync(A + f).toString('base64');
const css = `
@font-face{font-family:K;font-weight:600;src:url(${F('kufi-600.ttf')})}
@font-face{font-family:K;font-weight:800;src:url(${F('kufi-800.ttf')})}
@font-face{font-family:M;font-weight:600;src:url(${F('mont-700.ttf')})}
@font-face{font-family:M;font-weight:800;src:url(${F('mont-800.ttf')})}
html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:M,K;direction:rtl}
.wrap{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:20px;text-align:center}
.sh{text-shadow:0 6px 30px rgba(0,0,0,.8),0 2px 6px rgba(0,0,0,.95)}
.huge{font-weight:800;color:#fff;font-size:560px;line-height:1}
.big{font-weight:800;color:#fff;font-size:104px;line-height:1.2;white-space:nowrap}
.mid{font-weight:800;color:#fff;font-size:76px;line-height:1.35;max-width:1000px}
.sm{font-weight:600;color:#fff;font-size:54px;line-height:1.3}
.o{color:#eb6f24}
.tag{font-weight:800;color:#fff;background:#eb6f24;font-size:64px;padding:6px 44px 16px;border-radius:20px;white-space:nowrap;box-shadow:0 10px 30px rgba(0,0,0,.45)}
.navy{background:#1a1a2e;border:4px solid #3961a9}
.time{font-weight:800;color:#fff;font-size:150px;line-height:1;direction:ltr}
.time small{font-size:80px;color:#eb6f24;margin-left:18px}
.pill{background:#fff;border-radius:26px;padding:26px 44px;box-shadow:0 12px 40px rgba(0,0,0,.5)}
.pill svg{width:470px;height:auto;display:block}
.btn{font-weight:800;color:#fff;background:#eb6f24;font-size:92px;padding:16px 70px 36px;border-radius:999px;white-space:nowrap;box-shadow:0 14px 50px rgba(235,111,36,.55),0 4px 14px rgba(0,0,0,.5)}
.gt{position:absolute;left:0;right:0;top:0;height:900px;background:linear-gradient(rgba(8,8,22,.8),transparent)}
.gb{position:absolute;left:0;right:0;bottom:0;height:950px;background:linear-gradient(transparent,rgba(8,8,22,.85))}
.dim{position:absolute;inset:0;background:rgba(8,8,22,.62)}
`;
const top = (h, y = 230) => `<div class="gt"></div><div class="wrap sh" style="top:${y}px">${h}</div>`;
const bot = (h, y = 330) => `<div class="gb"></div><div class="wrap sh" style="bottom:${y}px">${h}</div>`;
const mid = (h) => `<div class="wrap sh" style="top:0;bottom:0;justify-content:center">${h}</div>`;
const tl = (t, ap, cap) => bot(`<div class="time">${t}<small>${ap}</small></div><div class="mid">${cap}</div>`, 300);
const pages = {
  // shared end card
  end: `<div class="dim"></div><div class="wrap sh" style="top:330px;gap:34px">
          <div class="big" style="font-size:112px">ليالي رأس السنة</div>
          <div class="mid" style="margin-top:-24px">مع <span class="o">فايب سكيب</span></div>
          <div class="tag navy" style="font-size:56px">31 ديسمبر و 1 يناير</div>
          <div class="sm">مخيم نوكس · جدة</div>
          <div class="btn" style="margin-top:50px">احجز الحين</div>
          <div class="pill" style="margin-top:40px">${logo}</div></div>`,
  // remakes of last year's edits
  r1_hook: top(`<div class="big">رجعت ليالي<br>رأس السنة</div><div class="tag">وهالسنة في مخيم نوكس جدة</div>`),
  r2_hook: top(`<div class="big">جاهز لـ <span class="o">2027</span>؟</div><div class="tag">ليالي رأس السنة · مخيم نوكس</div>`),
  r3_hook: top(`<div class="big">سهرة رأس السنة</div><div class="mid">بس هالمرة<br><span class="o">في قلب الصحراء</span></div>`),
  r4_hook: top(`<div class="big">ليلة رأس السنة</div><div class="tag navy">31 ديسمبر و 1 يناير</div>`),
  r6_hook: top(`<div class="big">عد تنازلي<br><span class="o">ما ينتسى</span></div><div class="tag">في مخيم نوكس جدة</div>`),
  r7_hook: top(`<div class="big">كل هذا<br><span class="o">في ليلة وحدة!</span></div><div class="tag">ليالي رأس السنة</div>`),
  r_nox: bot(`<div class="tag">مخيم نوكس · جدة</div>`),
  // V1 countdown
  v1_hook: top(`<div class="mid">وين بتكون</div><div class="big">أول دقيقة</div><div class="big o" style="margin-top:-20px">في 2027؟</div>`),
  v1_3: mid(`<div class="huge">3</div>`),
  v1_2: mid(`<div class="huge">2</div>`),
  v1_1: mid(`<div class="huge o">1</div>`),
  v1_a: top(`<div class="big">ليلة رأس السنة</div><div class="tag">في مخيم نوكس جدة</div>`),
  v1_b: bot(`<div class="mid">عد تنازلي وألعاب نارية</div>`),
  v1_c: bot(`<div class="mid">دي جي وعروض حية<br><span class="o">لين الفجر</span></div>`),
  // V2 two nights
  v2_hook: top(`<div class="big">ليلتين بس!</div><div class="tag">لا تفوتها</div>`),
  v2_a: bot(`<div class="tag" style="font-size:90px">31 ديسمبر</div>`),
  v2_b: bot(`<div class="tag navy" style="font-size:90px">1 يناير</div>`),
  v2_c: bot(`<div class="mid">إيقاعات وعروض حية</div>`),
  v2_d: bot(`<div class="mid">دي جي و<span class="o">أجواء نار</span></div>`),
  v2_e: bot(`<div class="mid">ألعاب نارية<br>عند منتصف الليل</div>`),
  // V3 itinerary
  v3_hook: top(`<div class="big"><span class="o">9 ساعات</span> حماس</div><div class="mid">من 5 العصر لين 2 الفجر</div>`),
  v3_5: tl('5:00', 'PM', 'فتح الأبواب والاستقبال'),
  v3_7: tl('7:00', 'PM', 'رصد فلكي وتلسكوب'),
  v3_8: tl('8:00', 'PM', 'ألعاب شعبية وأنشطة'),
  v3_9: tl('9:00', 'PM', 'عروض حية وموسيقى'),
  v3_12: tl('12:00', 'AM', 'عد تنازلي وألعاب نارية'),
  v3_1: tl('1:00', 'AM', 'حرب الألوان'),
  // V4 Nox location
  v4_hook: top(`<div class="big">رأس السنة</div><div class="mid">بس هالمرة<br><span class="o">في قلب الصحراء</span></div>`),
  v4_a: bot(`<div class="tag">مخيم نوكس · جدة</div>`),
  v4_b: bot(`<div class="mid" style="font-size:66px">كارتنق · بقي · خيل · جمال</div><div class="sm" style="opacity:.85">*برسوم إضافية</div>`),
  v4_c: top(`<div class="big">وإذا جاء الليل…</div>`, 300),
  v4_d: bot(`<div class="mid">تبدأ <span class="o">الحفلة</span></div>`),
  // V5 VIP
  v5_hook: top(`<div class="big">عيشها <span class="o">VIP</span></div><div class="mid">ليلة رأس السنة</div>`),
  v5_a: bot(`<div class="mid">صفوف أمامية</div>`),
  v5_b: bot(`<div class="mid">لاونج VIP</div>`),
  v5_c: bot(`<div class="mid">بوفيه ومشروبات</div>`),
  v5_d: bot(`<div class="mid">مسار دخول سريع</div>`),
};
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [k, h] of Object.entries(pages)) {
    await p.setContent(`<html><head><style>${css}</style></head><body>${h}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: OUT + k + '.png', omitBackground: true });
  }
  await b.close(); console.log('done', Object.keys(pages).length);
})();
