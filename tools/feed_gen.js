const { chromium } = require('playwright');
const out = '/home/user/qolay-catalog/media/feed';
require('fs').mkdirSync(out, {recursive:true});
const posts = {
 p1210: [
  ['Сколько часов в неделю вы отвечаете «сколько стоит?»','Посчитайте за 1 минуту','cover'],
  ['1','Сколько сообщений с вопросами о цене и наличии приходит в день?'],
  ['2','Сколько минут уходит на один ответ: найти фото, цену, написать?'],
  ['3','Умножьте одно на другое и на 7 дней. Это ваше время в переписке за неделю','last'],
 ],
 p1211: [['Меню, которое не надо перепечатывать','Поменяли цену или блюдо — меню по ссылке уже новое. Гость выбирает и отправляет заказ в WhatsApp.','cover1']],
 p1212: [
  ['5 правил фото товара на телефон','Чтобы каталог продавал сам','cover'],
  ['1','Снимайте у окна днём. Дневной свет лучше вспышки'],
  ['2','Простой фон: белая стена, стол, ткань одного цвета'],
  ['3','Один товар — одно фото. Без лишнего в кадре'],
  ['4','Держите телефон ровно и снимайте все товары с одного ракурса'],
  ['5','Протрите камеру перед съёмкой. Серьёзно 🙂','last'],
 ],
 p1213: [['Диван в 6 цветах — без 30 фото в директ','Все модели, цвета и размеры в одной ссылке. Клиент выбирает сам — вам приходит готовый заказ.','cover1']],
 p1214: [['«Без лука, двойной сыр» — уже в тексте заказа','Клиент пишет пожелание прямо в каталоге. Вам в WhatsApp приходит заказ, где всё указано: состав, адрес, комментарий.','cover1']],
 p1215: [
  ['Директ vs каталог','Один и тот же заказ — два пути','cover'],
  ['😩','Директ: «скиньте меню» → фото → «а это сколько?» → «есть доставка?» → ответ через час'],
  ['😌','Каталог: открыл ссылку → выбрал → корзина → заказ в WhatsApp со списком и суммой','last'],
 ],
 p1216: [['Клиент пишет в 23:40. Заказ всё равно ваш','Каталог работает, пока вы спите. Утром открываете WhatsApp — там готовый заказ со списком и суммой.','cover1']],
};
const css = `*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;background:#111;color:#f5ecd9;font-family:Inter,sans-serif;position:relative;overflow:hidden}
.glow{position:absolute;right:-200px;top:-200px;width:700px;height:700px;border-radius:50%;background:radial-gradient(#0E5A4A,transparent 70%);opacity:.7}
.wrap{position:absolute;inset:90px 80px 150px 80px;display:flex;flex-direction:column;justify-content:center}
h1{font-size:92px;line-height:1.08;font-weight:800;letter-spacing:-2px}
h1.s{font-size:76px}
p{font-size:42px;line-height:1.35;color:#b9ad92;margin-top:44px}
.num{font-size:260px;font-weight:800;color:#ff6b4a;line-height:1}
.t{font-size:64px;line-height:1.2;font-weight:700;margin-top:30px}
.foot{position:absolute;left:80px;bottom:70px;display:flex;align-items:center;gap:20px;font-size:38px;font-weight:600}
.dot{width:52px;height:52px;border-radius:50%;background:#ff6b4a;color:#111;display:flex;align-items:center;justify-content:center;font-size:34px}
.pg{position:absolute;right:80px;bottom:80px;font-size:32px;color:#7d745f}
.cta{margin-top:60px;display:inline-block;background:#25b865;color:#0b2a17;font-size:44px;font-weight:700;padding:26px 46px;border-radius:24px;align-self:flex-start}`;
(async()=>{
 const b = await chromium.launch(); const pg = await b.newPage({viewport:{width:1080,height:1350}});
 for (const [k,slides] of Object.entries(posts)) {
  for (let i=0;i<slides.length;i++){
   const [a,t,kind]=slides[i]; let body;
   if (kind==='cover'||kind==='cover1') body=`<h1 class="${a.length>34?'s':''}">${a}</h1><p>${t}</p>${kind==='cover1'?'<div class="cta">Напишите «ДЕМО» 👇</div>':''}`;
   else body=`<div class="num">${a}</div><div class="t">${t}</div>${kind==='last'&&true?'<div class="cta">Напишите «ДЕМО» 👇</div>':''}`;
   if (false) body=`<div class="num">${a}</div><div class="t">${t}</div><div class="cta">Напишите «ДЕМО» 👇</div>`;
   await pg.setContent(`<style>${css}</style><div class="glow"></div><div class="wrap">${body}</div><div class="foot"><div class="dot">✓</div>qolay.catalog</div>${slides.length>1?`<div class="pg">${i+1}/${slides.length}</div>`:''}`);
   await pg.screenshot({path:`${out}/${k}_${i+1}.png`});
  }
 }
 await b.close();
})();
