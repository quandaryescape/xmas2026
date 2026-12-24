// The whole year as one long street. Pure data, shared by browser and server.
export const MONTHS = ['JANUARY', 'FEBRUARY', 'MARCH', 'APRIL', 'MAY', 'JUNE', 'JULY', 'AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER'];
export const MSUB = ['NO KINGS RALLY', 'DISNEYLAND + THE BEACH', 'C2E2', 'ISTANBUL TO MONTENEGRO', 'SIX FLAGS + STARVED ROCK', 'HALF MARATHON + A WEDDING', 'MATT + SHELISE VISIT', 'AIR SHOW + REN FAIRE', 'ANNIVERSARY + CEDAR POINT', 'NIAGARA FALLS MARATHON', 'CHICAGO WITH FRIENDS', 'CHRISTMAS IN UTAH'];
// scene, month, width, fights [camera offset, waves], items [kind, x, y], helpers, cameos [who, x, steps forward], cameo label [text, x]
const RAW = [
  ['jan', 0, 800, [[40, ['crown*2', 'crown*2,elf*1']], [440, ['elf*3', 'crown*2,elf*1']]], [['cocoa', 330, 182], ['gaunt', 390, 170]], [], [], []],
  ['disney', 1, 440, [[120, ['peanut*3', 'peanut*2,elf*1']]], [['skates', 60, 180]], [], [['mom', 262], ['sis', 292], ['bro', 318], ['sis2', 362], ['capguy', 388], ['girl', 276, 3], ['boy', 305, 3], ['teen', 344, 3]], [["RHETT'S FAMILY", 336]]],
  ['beach', 1, 420, [[110, ['gull*3', 'peanut*2,gull*2']]], [['pizza', 392, 184]], [], [['mb2w', 292], ['mb2', 334]], []],
  ['c2e2', 2, 800, [[60, ['boxbot*2,ninja*1', 'ninja*2']], [460, ['ninja*2,boxbot*1', 'boxbot*2,ninja*1']]], [['printer', 356, 176], ['cocoa', 730, 190]], ['stevee', 'piper'], [], []],
  ['istanbul', 3, 420, [[110, ['gull*2,elf*1', 'statue*1,elf*1']]], [['drpepper', 60, 176]], [], [], []],
  ['croatia', 3, 440, [[130, ['pizza*3', 'statue*1,pizza*2']]], [['pizza', 404, 180]], [], [], []],
  ['kotor', 3, 380, [[90, ['pizza*2,gull*2']]], [['lock', 70, 182]], [], [], []],
  ['sixflags', 4, 440, [[120, ['raccoon*2,popcorn*1', 'raccoon*3']]], [['medal', 70, 178]], [], [], []],
  ['starved', 4, 440, [[130, ['mosq*3', 'raccoon*2,mosq*2']]], [['cocoa', 400, 186]], ['stevee', 'piper'], [], []],
  ['halfmara', 5, 440, [[120, ['cone*3', 'cone*2,goose*1']]], [['skates', 60, 184]], ['steverun'], [], []],
  ['wedding', 5, 440, [[130, ['cake*1,elf*1', 'cake*1,elf*2']]], [['bomb', 400, 178]], [], [['mom2', 40], ['dad', 66], ['sisb', 100], ['bro', 126], ['bride', 206], ['groom', 232], ['blonde2', 298], ['sis2', 336], ['capguy', 362], ['girl', 84, 3], ['boy', 113, 3], ['teen', 146, 3]], []],
  ['bean', 6, 440, [[120, ['caps*3', 'caps*3']]], [['greenie', 60, 186]], [], [['matt', 330], ['shelise', 354], ['kida', 374], ['kidb', 390]], [['MATT + SHELISE', 358]]],
  ['museum', 6, 440, [[130, ['caps*2', 'rex*1,caps*2']]], [['printer', 66, 178], ['cocoa', 410, 186]], [], [['matt', 146], ['shelise', 168], ['kida', 196], ['kidb', 236]], [['MATT + SHELISE', 158]]],
  ['airshow', 7, 440, [[120, ['plane*3', 'gull*2,plane*2']]], [['lock', 64, 178]], [], [], []],
  ['renfaire', 7, 460, [[130, ['knight*1,elf*2', 'knight*2']]], [['gaunt', 70, 184], ['pizza', 424, 180]], ['pirate'], [], []],
  ['michelin', 8, 420, [[100, ['chef*2', 'chef*2,pizza*1']]], [['drpepper', 390, 178]], [], [], []],
  ['cedar', 8, 440, [[130, ['ghost*3', 'ghost*2,popcorn*1']]], [['cocoa', 60, 188], ['bomb', 410, 176]], ['stevee', 'piper'], [], []],
  ['niagara', 9, 800, [[60, ['goose*3', 'barrel*2']], [450, ['goose*2,barrel*1', 'goose*3,barrel*1']]], [['medal', 370, 178], ['pizza', 740, 186]], ['steverun'], [['mdad', 612], ['mmom', 636]], [["MARY'S MOM + DAD", 624]]],
  ['friends', 10, 800, [[60, ['popcorn*1,turkey*2', 'turkey*2,popcorn*1']], [440, ['ninja*2,turkey*1', 'turkey*3,popcorn*1']]], [['printer', 360, 180], ['lock', 724, 176]], ['joe', 'dal'], [], []],
  ['dec', 11, 800, [[50, ['ginger*3', 'nutc*2,elf*1']], [430, ['ginger*2,nutc*1', 'elf*2,nutc*2']]], [['cocoa', 340, 184], ['greenie', 700, 176], ['pizza', 724, 196], ['drpepper', 748, 180]], [], [['mbro', 92], ['mbrow', 118], ['mdad2', 148], ['mmom2', 174], ['msis', 250], ['msish', 276], ['mom2', 440], ['dad', 466], ['sisb', 500], ['stache', 526], ['blonde', 566], ['apron', 594], ['capguy', 620], ['bro2', 660], ['navy', 686], ['girl', 484, 3], ['boy', 513, 3], ['teen', 550, 3]], []],
  ['boss', 12, 460, [[190, ['boss*1']]], [['gaunt', 40, 176], ['medal', 90, 190]], [], [], []],
];
export const SCENES = []; export const ZONES = []; export const ITEMS = []; export const HELP = [];
let x = 0;
RAW.forEach(([n, m, w, z, it, h, cam, lab], i) => {
  SCENES.push({ n, m, x, w, h, cam, lab, i });
  for (const [o, waves] of z) ZONES.push({ x: x + o, sc: i, waves: waves.map(s => s.split(',').flatMap(q => { const [t, k] = q.split('*'); return Array(+k).fill(t); })) });
  for (const [k, ox, y] of it) ITEMS.push({ k, x: x + ox, y });
  x += w;
});
export const LEN = x;
export const FLYBY = [SCENES[10].x + 40, SCENES[16].x + 30];     // Doom Claus buzzes the party in his sleigh
export const sceneAt = X => { let i = SCENES.length - 1; while (i > 0 && SCENES[i].x > X) i--; return SCENES[i]; };
