// Renders transparent 1080x1920 PNG text cards for the Layali New Year reels.
const { chromium } = require('playwright');
const fs = require('fs');
const A = '/home/user/SightScape-AI/drift-vertical/assets/';
const OUT = '/home/user/SightScape-AI/layali/cb/ov/';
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
const cap = (h) => `<div class="gb"></div><div class="wrap sh" style="bottom:360px">${h}</div>`;
const pages = {
  end: `<div class="dim"></div><div class="wrap sh" style="top:330px;gap:34px">
          <div class="big" style="font-size:112px">ليالي رأس السنة</div>
          <div class="mid" style="margin-top:-24px">مع <span class="o">فايب سكيب</span></div>
          <div class="tag navy" style="font-size:56px">31 ديسمبر و 1 يناير</div>
          <div class="sm">مخيم نوكس · جدة</div>
          <div class="btn" style="margin-top:50px">احجز الحين</div>
          <div class="pill" style="margin-top:40px">${logo}</div></div>`,
  
  t_hook: top(`<div class="big">ليالي رأس السنة</div><div class="tag">مخيم نوكس · جدة</div>`, 200),
  t1: cap(`<div class="mid">هالسنة فعاليتنا <span class="o">مختلفة</span></div>`),
  t2: cap(`<div class="big">أكبر · <span class="o">أفخم</span> · أرقى</div>`),
  t3: cap(`<div class="big">وأنشطة <span class="o">أكثر</span></div>`),
  t4: cap(`<div class="mid">خلّونا ناخذكم <span class="o">جولة</span></div>`),
  t5: cap(`<div class="tag" style="font-size:84px;direction:ltr">VIP Lounge</div><div class="mid">للناس الراقية</div>`),
  t6: cap(`<div class="mid">تخيّل تاكل <span class="o">ستيك ولوبستر</span><br>وشرمب</div>`),
  t7: cap(`<div class="mid">أفضل الـ <span class="o">DJs</span></div>`),
  t8: cap(`<div class="big">أكثر من <span class="o">30</span> نشاط</div>`),
  t9: cap(`<div class="mid">بقي · خيل · كارتنق · جمال</div><div class="sm" style="font-size:40px;opacity:.85">*بعض الأنشطة برسوم إضافية</div>`),
  t10: cap(`<div class="tag" style="font-size:80px">الخميس 31 ديسمبر</div>`),
  t11: cap(`<div class="tag navy" style="font-size:80px">الجمعة 1 يناير</div>`),
  t12: cap(`<div class="mid">اكتب كومنت</div><div class="tag" style="font-size:76px">ليالي رأس السنة</div><div class="mid" style="font-size:64px">ونرسلك كل التفاصيل</div>`),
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
