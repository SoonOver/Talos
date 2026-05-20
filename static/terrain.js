// TALOS Indonesia 3D Terrain Engine
import*as THREE from'three';
import{OrbitControls}from'three/addons/controls/OrbitControls.js';

// === SIMPLEX NOISE (compact) ===
class SimplexNoise{constructor(s=Math.random){this.p=new Uint8Array(512);const p=new Uint8Array(256);for(let i=0;i<256;i++)p[i]=i;for(let i=255;i>0;i--){const j=Math.floor(s()*i);[p[i],p[j]]=[p[j],p[i]]}for(let i=0;i<512;i++)this.p[i]=p[i&255]}
noise2D(x,y){const F2=.5*(Math.sqrt(3)-1),G2=(3-Math.sqrt(3))/6;const s=(x+y)*F2;let i=Math.floor(x+s),j=Math.floor(y+s);const t=(i+j)*G2;const X0=i-t,Y0=j-t,x0=x-X0,y0=y-Y0;let i1,j1;if(x0>y0){i1=1;j1=0}else{i1=0;j1=1}
const x1=x0-i1+G2,y1=y0-j1+G2,x2=x0-1+2*G2,y2=y0-1+2*G2;i&=255;j&=255;const gi0=this.p[i+this.p[j]]%12,gi1=this.p[i+i1+this.p[j+j1]]%12,gi2=this.p[i+1+this.p[j+1]]%12;
const g=[[1,1],[-1,1],[1,-1],[-1,-1],[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,1],[1,-1],[-1,-1]];
let n0=0,n1=0,n2=0,t0=.5-x0*x0-y0*y0;if(t0>0){t0*=t0;n0=t0*t0*(g[gi0][0]*x0+g[gi0][1]*y0)}
let t1=.5-x1*x1-y1*y1;if(t1>0){t1*=t1;n1=t1*t1*(g[gi1][0]*x1+g[gi1][1]*y1)}
let t2=.5-x2*x2-y2*y2;if(t2>0){t2*=t2;n2=t2*t2*(g[gi2][0]*x2+g[gi2][1]*y2)}
return 70*(n0+n1+n2)}}

const CITIES={
 blitar:{lat:-8.09,lon:112.16,name:"Blitar",desc:"Kota Proklamator.",size:"small"},
 banda_aceh:{lat:5.5483,lon:95.3238,name:"Banda Aceh",desc:"Ibukota Provinsi Aceh. Serambi Mekkah.",size:"medium"},
 padang:{lat:-0.9492,lon:100.3543,name:"Padang",desc:"Ibukota Sumbar. Pusat budaya Minangkabau.",size:"medium"},
 pekanbaru:{lat:0.5071,lon:101.4478,name:"Pekanbaru",desc:"Ibukota Riau. Pusat ekonomi Sumatera.",size:"medium"},
 jambi:{lat:-1.6101,lon:103.6131,name:"Jambi",desc:"Ibukota Provinsi Jambi.",size:"small"},
 bengkulu:{lat:-3.7928,lon:102.2608,name:"Bengkulu",desc:"Kota bersejarah di barat Sumatera.",size:"small"},
 bandar_lampung:{lat:-5.45,lon:105.2667,name:"Bandar Lampung",desc:"Gerbang Sumatera dari Pulau Jawa.",size:"medium"},
 batam:{lat:1.0456,lon:104.0305,name:"Batam",desc:"Zona perdagangan bebas. Dekat Singapura.",size:"medium"},
 pangkal_pinang:{lat:-2.1293,lon:106.1135,name:"Pangkal Pinang",desc:"Ibukota Bangka Belitung.",size:"small"},
 serang:{lat:-6.12,lon:106.1503,name:"Serang",desc:"Ibukota Provinsi Banten.",size:"small"},
 tangerang:{lat:-6.1702,lon:106.6403,name:"Tangerang",desc:"Pusat industri dekat Jakarta.",size:"large"},
 bekasi:{lat:-6.2383,lon:106.9756,name:"Bekasi",desc:"Kota satelit megapolitan Jakarta.",size:"large"},
 bogor:{lat:-6.5971,lon:106.79,name:"Bogor",desc:"Kota Hujan. Kebun Raya Bogor.",size:"medium"},
 depok:{lat:-6.4025,lon:106.7942,name:"Depok",desc:"Pusat pendidikan UI.",size:"medium"},
 sukabumi:{lat:-6.9237,lon:106.9287,name:"Sukabumi",desc:"Kota di kaki Gunung Gede.",size:"small"},
 tasikmalaya:{lat:-7.3196,lon:108.2022,name:"Tasikmalaya",desc:"Sang Mutiara dari Priangan Timur.",size:"small"},
 purwokerto:{lat:-7.4214,lon:109.2302,name:"Purwokerto",desc:"Kota satria di Banyumas.",size:"small"},
 magelang:{lat:-7.4705,lon:110.2178,name:"Magelang",desc:"Kota militer dan dekat Borobudur.",size:"small"},
 surakarta:{lat:-7.5666,lon:110.8266,name:"Surakarta",desc:"Juga dikenal sebagai Solo. Pusat budaya Jawa.",size:"medium"},
 jember:{lat:-8.1721,lon:113.6995,name:"Jember",desc:"Kota karnaval di Jawa Timur.",size:"small"},
 banyuwangi:{lat:-8.2192,lon:114.3692,name:"Banyuwangi",desc:"The Sunrise of Java.",size:"small"},
 palangkaraya:{lat:-2.2083,lon:113.9167,name:"Palangkaraya",desc:"Ibukota Kalteng. Kota terluas di Indonesia.",size:"medium"},
 banjarmasin:{lat:-3.3167,lon:114.5901,name:"Banjarmasin",desc:"Kota Seribu Sungai.",size:"medium"},
 samarinda:{lat:-0.5022,lon:117.1536,name:"Samarinda",desc:"Ibukota Kaltim, di tepi Sungai Mahakam.",size:"medium"},
 tarakan:{lat:3.3069,lon:117.6333,name:"Tarakan",desc:"Kota minyak di Kalimantan Utara.",size:"small"},
 palu:{lat:-0.8917,lon:119.8707,name:"Palu",desc:"Ibukota Sulteng. Terletak di Teluk Palu.",size:"medium"},
 kendari:{lat:-3.9985,lon:122.5127,name:"Kendari",desc:"Ibukota Sulawesi Tenggara.",size:"small"},
 gorontalo:{lat:0.5435,lon:123.0568,name:"Gorontalo",desc:"Kota Serambi Madinah di Sulawesi.",size:"small"},
 mataram:{lat:-8.5833,lon:116.1167,name:"Mataram",desc:"Ibukota NTB di Pulau Lombok.",size:"medium"},
 kupang:{lat:-10.1772,lon:123.607,name:"Kupang",desc:"Ibukota NTT. Kota Karang.",size:"medium"},
 ambon:{lat:-3.6958,lon:128.1814,name:"Ambon",desc:"Ibukota Maluku. Kota Musik Dunia.",size:"medium"},
 ternate:{lat:0.7933,lon:127.3842,name:"Ternate",desc:"Kota rempah di kaki Gunung Gamalama.",size:"small"},
 sorong:{lat:-0.8761,lon:131.2556,name:"Sorong",desc:"Gerbang menuju Raja Ampat.",size:"medium"},
 manokwari:{lat:-0.8615,lon:134.062,name:"Manokwari",desc:"Ibukota Papua Barat.",size:"small"},
 timika:{lat:-4.5297,lon:136.8853,name:"Timika",desc:"Pusat industri tambang Papua.",size:"small"},
 merauke:{lat:-8.4991,lon:140.4042,name:"Merauke",desc:"Kota paling timur di Indonesia.",size:"small"},
 tegal:{lat:-6.86,lon:109.14,name:"Tegal",desc:"Kota Bahari.",size:"small"},
 banda_aceh:{lat:5.5483,lon:95.3238,name:"Banda Aceh",desc:"Ibukota Provinsi Aceh. Serambi Mekkah.",size:"medium"},
 padang:{lat:-0.9492,lon:100.3543,name:"Padang",desc:"Ibukota Sumbar. Pusat budaya Minangkabau.",size:"medium"},
 pekanbaru:{lat:0.5071,lon:101.4478,name:"Pekanbaru",desc:"Ibukota Riau. Pusat ekonomi Sumatera.",size:"medium"},
 jambi:{lat:-1.6101,lon:103.6131,name:"Jambi",desc:"Ibukota Provinsi Jambi.",size:"small"},
 bengkulu:{lat:-3.7928,lon:102.2608,name:"Bengkulu",desc:"Kota bersejarah di barat Sumatera.",size:"small"},
 bandar_lampung:{lat:-5.45,lon:105.2667,name:"Bandar Lampung",desc:"Gerbang Sumatera dari Pulau Jawa.",size:"medium"},
 batam:{lat:1.0456,lon:104.0305,name:"Batam",desc:"Zona perdagangan bebas. Dekat Singapura.",size:"medium"},
 pangkal_pinang:{lat:-2.1293,lon:106.1135,name:"Pangkal Pinang",desc:"Ibukota Bangka Belitung.",size:"small"},
 serang:{lat:-6.12,lon:106.1503,name:"Serang",desc:"Ibukota Provinsi Banten.",size:"small"},
 tangerang:{lat:-6.1702,lon:106.6403,name:"Tangerang",desc:"Pusat industri dekat Jakarta.",size:"large"},
 bekasi:{lat:-6.2383,lon:106.9756,name:"Bekasi",desc:"Kota satelit megapolitan Jakarta.",size:"large"},
 bogor:{lat:-6.5971,lon:106.79,name:"Bogor",desc:"Kota Hujan. Kebun Raya Bogor.",size:"medium"},
 depok:{lat:-6.4025,lon:106.7942,name:"Depok",desc:"Pusat pendidikan UI.",size:"medium"},
 sukabumi:{lat:-6.9237,lon:106.9287,name:"Sukabumi",desc:"Kota di kaki Gunung Gede.",size:"small"},
 tasikmalaya:{lat:-7.3196,lon:108.2022,name:"Tasikmalaya",desc:"Sang Mutiara dari Priangan Timur.",size:"small"},
 purwokerto:{lat:-7.4214,lon:109.2302,name:"Purwokerto",desc:"Kota satria di Banyumas.",size:"small"},
 magelang:{lat:-7.4705,lon:110.2178,name:"Magelang",desc:"Kota militer dan dekat Borobudur.",size:"small"},
 surakarta:{lat:-7.5666,lon:110.8266,name:"Surakarta",desc:"Juga dikenal sebagai Solo. Pusat budaya Jawa.",size:"medium"},
 jember:{lat:-8.1721,lon:113.6995,name:"Jember",desc:"Kota karnaval di Jawa Timur.",size:"small"},
 banyuwangi:{lat:-8.2192,lon:114.3692,name:"Banyuwangi",desc:"The Sunrise of Java.",size:"small"},
 palangkaraya:{lat:-2.2083,lon:113.9167,name:"Palangkaraya",desc:"Ibukota Kalteng. Kota terluas di Indonesia.",size:"medium"},
 banjarmasin:{lat:-3.3167,lon:114.5901,name:"Banjarmasin",desc:"Kota Seribu Sungai.",size:"medium"},
 samarinda:{lat:-0.5022,lon:117.1536,name:"Samarinda",desc:"Ibukota Kaltim, di tepi Sungai Mahakam.",size:"medium"},
 tarakan:{lat:3.3069,lon:117.6333,name:"Tarakan",desc:"Kota minyak di Kalimantan Utara.",size:"small"},
 palu:{lat:-0.8917,lon:119.8707,name:"Palu",desc:"Ibukota Sulteng. Terletak di Teluk Palu.",size:"medium"},
 kendari:{lat:-3.9985,lon:122.5127,name:"Kendari",desc:"Ibukota Sulawesi Tenggara.",size:"small"},
 gorontalo:{lat:0.5435,lon:123.0568,name:"Gorontalo",desc:"Kota Serambi Madinah di Sulawesi.",size:"small"},
 mataram:{lat:-8.5833,lon:116.1167,name:"Mataram",desc:"Ibukota NTB di Pulau Lombok.",size:"medium"},
 kupang:{lat:-10.1772,lon:123.607,name:"Kupang",desc:"Ibukota NTT. Kota Karang.",size:"medium"},
 ambon:{lat:-3.6958,lon:128.1814,name:"Ambon",desc:"Ibukota Maluku. Kota Musik Dunia.",size:"medium"},
 ternate:{lat:0.7933,lon:127.3842,name:"Ternate",desc:"Kota rempah di kaki Gunung Gamalama.",size:"small"},
 sorong:{lat:-0.8761,lon:131.2556,name:"Sorong",desc:"Gerbang menuju Raja Ampat.",size:"medium"},
 manokwari:{lat:-0.8615,lon:134.062,name:"Manokwari",desc:"Ibukota Papua Barat.",size:"small"},
 timika:{lat:-4.5297,lon:136.8853,name:"Timika",desc:"Pusat industri tambang Papua.",size:"small"},
 merauke:{lat:-8.4991,lon:140.4042,name:"Merauke",desc:"Kota paling timur di Indonesia.",size:"small"},
 madiun:{lat:-7.62,lon:111.52,name:"Madiun",desc:"Kota Gadis.",size:"small"},
 banda_aceh:{lat:5.5483,lon:95.3238,name:"Banda Aceh",desc:"Ibukota Provinsi Aceh. Serambi Mekkah.",size:"medium"},
 padang:{lat:-0.9492,lon:100.3543,name:"Padang",desc:"Ibukota Sumbar. Pusat budaya Minangkabau.",size:"medium"},
 pekanbaru:{lat:0.5071,lon:101.4478,name:"Pekanbaru",desc:"Ibukota Riau. Pusat ekonomi Sumatera.",size:"medium"},
 jambi:{lat:-1.6101,lon:103.6131,name:"Jambi",desc:"Ibukota Provinsi Jambi.",size:"small"},
 bengkulu:{lat:-3.7928,lon:102.2608,name:"Bengkulu",desc:"Kota bersejarah di barat Sumatera.",size:"small"},
 bandar_lampung:{lat:-5.45,lon:105.2667,name:"Bandar Lampung",desc:"Gerbang Sumatera dari Pulau Jawa.",size:"medium"},
 batam:{lat:1.0456,lon:104.0305,name:"Batam",desc:"Zona perdagangan bebas. Dekat Singapura.",size:"medium"},
 pangkal_pinang:{lat:-2.1293,lon:106.1135,name:"Pangkal Pinang",desc:"Ibukota Bangka Belitung.",size:"small"},
 serang:{lat:-6.12,lon:106.1503,name:"Serang",desc:"Ibukota Provinsi Banten.",size:"small"},
 tangerang:{lat:-6.1702,lon:106.6403,name:"Tangerang",desc:"Pusat industri dekat Jakarta.",size:"large"},
 bekasi:{lat:-6.2383,lon:106.9756,name:"Bekasi",desc:"Kota satelit megapolitan Jakarta.",size:"large"},
 bogor:{lat:-6.5971,lon:106.79,name:"Bogor",desc:"Kota Hujan. Kebun Raya Bogor.",size:"medium"},
 depok:{lat:-6.4025,lon:106.7942,name:"Depok",desc:"Pusat pendidikan UI.",size:"medium"},
 sukabumi:{lat:-6.9237,lon:106.9287,name:"Sukabumi",desc:"Kota di kaki Gunung Gede.",size:"small"},
 tasikmalaya:{lat:-7.3196,lon:108.2022,name:"Tasikmalaya",desc:"Sang Mutiara dari Priangan Timur.",size:"small"},
 purwokerto:{lat:-7.4214,lon:109.2302,name:"Purwokerto",desc:"Kota satria di Banyumas.",size:"small"},
 magelang:{lat:-7.4705,lon:110.2178,name:"Magelang",desc:"Kota militer dan dekat Borobudur.",size:"small"},
 surakarta:{lat:-7.5666,lon:110.8266,name:"Surakarta",desc:"Juga dikenal sebagai Solo. Pusat budaya Jawa.",size:"medium"},
 jember:{lat:-8.1721,lon:113.6995,name:"Jember",desc:"Kota karnaval di Jawa Timur.",size:"small"},
 banyuwangi:{lat:-8.2192,lon:114.3692,name:"Banyuwangi",desc:"The Sunrise of Java.",size:"small"},
 palangkaraya:{lat:-2.2083,lon:113.9167,name:"Palangkaraya",desc:"Ibukota Kalteng. Kota terluas di Indonesia.",size:"medium"},
 banjarmasin:{lat:-3.3167,lon:114.5901,name:"Banjarmasin",desc:"Kota Seribu Sungai.",size:"medium"},
 samarinda:{lat:-0.5022,lon:117.1536,name:"Samarinda",desc:"Ibukota Kaltim, di tepi Sungai Mahakam.",size:"medium"},
 tarakan:{lat:3.3069,lon:117.6333,name:"Tarakan",desc:"Kota minyak di Kalimantan Utara.",size:"small"},
 palu:{lat:-0.8917,lon:119.8707,name:"Palu",desc:"Ibukota Sulteng. Terletak di Teluk Palu.",size:"medium"},
 kendari:{lat:-3.9985,lon:122.5127,name:"Kendari",desc:"Ibukota Sulawesi Tenggara.",size:"small"},
 gorontalo:{lat:0.5435,lon:123.0568,name:"Gorontalo",desc:"Kota Serambi Madinah di Sulawesi.",size:"small"},
 mataram:{lat:-8.5833,lon:116.1167,name:"Mataram",desc:"Ibukota NTB di Pulau Lombok.",size:"medium"},
 kupang:{lat:-10.1772,lon:123.607,name:"Kupang",desc:"Ibukota NTT. Kota Karang.",size:"medium"},
 ambon:{lat:-3.6958,lon:128.1814,name:"Ambon",desc:"Ibukota Maluku. Kota Musik Dunia.",size:"medium"},
 ternate:{lat:0.7933,lon:127.3842,name:"Ternate",desc:"Kota rempah di kaki Gunung Gamalama.",size:"small"},
 sorong:{lat:-0.8761,lon:131.2556,name:"Sorong",desc:"Gerbang menuju Raja Ampat.",size:"medium"},
 manokwari:{lat:-0.8615,lon:134.062,name:"Manokwari",desc:"Ibukota Papua Barat.",size:"small"},
 timika:{lat:-4.5297,lon:136.8853,name:"Timika",desc:"Pusat industri tambang Papua.",size:"small"},
 merauke:{lat:-8.4991,lon:140.4042,name:"Merauke",desc:"Kota paling timur di Indonesia.",size:"small"},
 cirebon:{lat:-6.73,lon:108.55,name:"Cirebon",desc:"Kota Udang.",size:"small"},
 banda_aceh:{lat:5.5483,lon:95.3238,name:"Banda Aceh",desc:"Ibukota Provinsi Aceh. Serambi Mekkah.",size:"medium"},
 padang:{lat:-0.9492,lon:100.3543,name:"Padang",desc:"Ibukota Sumbar. Pusat budaya Minangkabau.",size:"medium"},
 pekanbaru:{lat:0.5071,lon:101.4478,name:"Pekanbaru",desc:"Ibukota Riau. Pusat ekonomi Sumatera.",size:"medium"},
 jambi:{lat:-1.6101,lon:103.6131,name:"Jambi",desc:"Ibukota Provinsi Jambi.",size:"small"},
 bengkulu:{lat:-3.7928,lon:102.2608,name:"Bengkulu",desc:"Kota bersejarah di barat Sumatera.",size:"small"},
 bandar_lampung:{lat:-5.45,lon:105.2667,name:"Bandar Lampung",desc:"Gerbang Sumatera dari Pulau Jawa.",size:"medium"},
 batam:{lat:1.0456,lon:104.0305,name:"Batam",desc:"Zona perdagangan bebas. Dekat Singapura.",size:"medium"},
 pangkal_pinang:{lat:-2.1293,lon:106.1135,name:"Pangkal Pinang",desc:"Ibukota Bangka Belitung.",size:"small"},
 serang:{lat:-6.12,lon:106.1503,name:"Serang",desc:"Ibukota Provinsi Banten.",size:"small"},
 tangerang:{lat:-6.1702,lon:106.6403,name:"Tangerang",desc:"Pusat industri dekat Jakarta.",size:"large"},
 bekasi:{lat:-6.2383,lon:106.9756,name:"Bekasi",desc:"Kota satelit megapolitan Jakarta.",size:"large"},
 bogor:{lat:-6.5971,lon:106.79,name:"Bogor",desc:"Kota Hujan. Kebun Raya Bogor.",size:"medium"},
 depok:{lat:-6.4025,lon:106.7942,name:"Depok",desc:"Pusat pendidikan UI.",size:"medium"},
 sukabumi:{lat:-6.9237,lon:106.9287,name:"Sukabumi",desc:"Kota di kaki Gunung Gede.",size:"small"},
 tasikmalaya:{lat:-7.3196,lon:108.2022,name:"Tasikmalaya",desc:"Sang Mutiara dari Priangan Timur.",size:"small"},
 purwokerto:{lat:-7.4214,lon:109.2302,name:"Purwokerto",desc:"Kota satria di Banyumas.",size:"small"},
 magelang:{lat:-7.4705,lon:110.2178,name:"Magelang",desc:"Kota militer dan dekat Borobudur.",size:"small"},
 surakarta:{lat:-7.5666,lon:110.8266,name:"Surakarta",desc:"Juga dikenal sebagai Solo. Pusat budaya Jawa.",size:"medium"},
 jember:{lat:-8.1721,lon:113.6995,name:"Jember",desc:"Kota karnaval di Jawa Timur.",size:"small"},
 banyuwangi:{lat:-8.2192,lon:114.3692,name:"Banyuwangi",desc:"The Sunrise of Java.",size:"small"},
 palangkaraya:{lat:-2.2083,lon:113.9167,name:"Palangkaraya",desc:"Ibukota Kalteng. Kota terluas di Indonesia.",size:"medium"},
 banjarmasin:{lat:-3.3167,lon:114.5901,name:"Banjarmasin",desc:"Kota Seribu Sungai.",size:"medium"},
 samarinda:{lat:-0.5022,lon:117.1536,name:"Samarinda",desc:"Ibukota Kaltim, di tepi Sungai Mahakam.",size:"medium"},
 tarakan:{lat:3.3069,lon:117.6333,name:"Tarakan",desc:"Kota minyak di Kalimantan Utara.",size:"small"},
 palu:{lat:-0.8917,lon:119.8707,name:"Palu",desc:"Ibukota Sulteng. Terletak di Teluk Palu.",size:"medium"},
 kendari:{lat:-3.9985,lon:122.5127,name:"Kendari",desc:"Ibukota Sulawesi Tenggara.",size:"small"},
 gorontalo:{lat:0.5435,lon:123.0568,name:"Gorontalo",desc:"Kota Serambi Madinah di Sulawesi.",size:"small"},
 mataram:{lat:-8.5833,lon:116.1167,name:"Mataram",desc:"Ibukota NTB di Pulau Lombok.",size:"medium"},
 kupang:{lat:-10.1772,lon:123.607,name:"Kupang",desc:"Ibukota NTT. Kota Karang.",size:"medium"},
 ambon:{lat:-3.6958,lon:128.1814,name:"Ambon",desc:"Ibukota Maluku. Kota Musik Dunia.",size:"medium"},
 ternate:{lat:0.7933,lon:127.3842,name:"Ternate",desc:"Kota rempah di kaki Gunung Gamalama.",size:"small"},
 sorong:{lat:-0.8761,lon:131.2556,name:"Sorong",desc:"Gerbang menuju Raja Ampat.",size:"medium"},
 manokwari:{lat:-0.8615,lon:134.062,name:"Manokwari",desc:"Ibukota Papua Barat.",size:"small"},
 timika:{lat:-4.5297,lon:136.8853,name:"Timika",desc:"Pusat industri tambang Papua.",size:"small"},
 merauke:{lat:-8.4991,lon:140.4042,name:"Merauke",desc:"Kota paling timur di Indonesia.",size:"small"},
 kediri:{lat:-7.84,lon:112.01,name:"Kediri",desc:"Pusat industri rokok.",size:"small"},
 banda_aceh:{lat:5.5483,lon:95.3238,name:"Banda Aceh",desc:"Ibukota Provinsi Aceh. Serambi Mekkah.",size:"medium"},
 padang:{lat:-0.9492,lon:100.3543,name:"Padang",desc:"Ibukota Sumbar. Pusat budaya Minangkabau.",size:"medium"},
 pekanbaru:{lat:0.5071,lon:101.4478,name:"Pekanbaru",desc:"Ibukota Riau. Pusat ekonomi Sumatera.",size:"medium"},
 jambi:{lat:-1.6101,lon:103.6131,name:"Jambi",desc:"Ibukota Provinsi Jambi.",size:"small"},
 bengkulu:{lat:-3.7928,lon:102.2608,name:"Bengkulu",desc:"Kota bersejarah di barat Sumatera.",size:"small"},
 bandar_lampung:{lat:-5.45,lon:105.2667,name:"Bandar Lampung",desc:"Gerbang Sumatera dari Pulau Jawa.",size:"medium"},
 batam:{lat:1.0456,lon:104.0305,name:"Batam",desc:"Zona perdagangan bebas. Dekat Singapura.",size:"medium"},
 pangkal_pinang:{lat:-2.1293,lon:106.1135,name:"Pangkal Pinang",desc:"Ibukota Bangka Belitung.",size:"small"},
 serang:{lat:-6.12,lon:106.1503,name:"Serang",desc:"Ibukota Provinsi Banten.",size:"small"},
 tangerang:{lat:-6.1702,lon:106.6403,name:"Tangerang",desc:"Pusat industri dekat Jakarta.",size:"large"},
 bekasi:{lat:-6.2383,lon:106.9756,name:"Bekasi",desc:"Kota satelit megapolitan Jakarta.",size:"large"},
 bogor:{lat:-6.5971,lon:106.79,name:"Bogor",desc:"Kota Hujan. Kebun Raya Bogor.",size:"medium"},
 depok:{lat:-6.4025,lon:106.7942,name:"Depok",desc:"Pusat pendidikan UI.",size:"medium"},
 sukabumi:{lat:-6.9237,lon:106.9287,name:"Sukabumi",desc:"Kota di kaki Gunung Gede.",size:"small"},
 tasikmalaya:{lat:-7.3196,lon:108.2022,name:"Tasikmalaya",desc:"Sang Mutiara dari Priangan Timur.",size:"small"},
 purwokerto:{lat:-7.4214,lon:109.2302,name:"Purwokerto",desc:"Kota satria di Banyumas.",size:"small"},
 magelang:{lat:-7.4705,lon:110.2178,name:"Magelang",desc:"Kota militer dan dekat Borobudur.",size:"small"},
 surakarta:{lat:-7.5666,lon:110.8266,name:"Surakarta",desc:"Juga dikenal sebagai Solo. Pusat budaya Jawa.",size:"medium"},
 jember:{lat:-8.1721,lon:113.6995,name:"Jember",desc:"Kota karnaval di Jawa Timur.",size:"small"},
 banyuwangi:{lat:-8.2192,lon:114.3692,name:"Banyuwangi",desc:"The Sunrise of Java.",size:"small"},
 palangkaraya:{lat:-2.2083,lon:113.9167,name:"Palangkaraya",desc:"Ibukota Kalteng. Kota terluas di Indonesia.",size:"medium"},
 banjarmasin:{lat:-3.3167,lon:114.5901,name:"Banjarmasin",desc:"Kota Seribu Sungai.",size:"medium"},
 samarinda:{lat:-0.5022,lon:117.1536,name:"Samarinda",desc:"Ibukota Kaltim, di tepi Sungai Mahakam.",size:"medium"},
 tarakan:{lat:3.3069,lon:117.6333,name:"Tarakan",desc:"Kota minyak di Kalimantan Utara.",size:"small"},
 palu:{lat:-0.8917,lon:119.8707,name:"Palu",desc:"Ibukota Sulteng. Terletak di Teluk Palu.",size:"medium"},
 kendari:{lat:-3.9985,lon:122.5127,name:"Kendari",desc:"Ibukota Sulawesi Tenggara.",size:"small"},
 gorontalo:{lat:0.5435,lon:123.0568,name:"Gorontalo",desc:"Kota Serambi Madinah di Sulawesi.",size:"small"},
 mataram:{lat:-8.5833,lon:116.1167,name:"Mataram",desc:"Ibukota NTB di Pulau Lombok.",size:"medium"},
 kupang:{lat:-10.1772,lon:123.607,name:"Kupang",desc:"Ibukota NTT. Kota Karang.",size:"medium"},
 ambon:{lat:-3.6958,lon:128.1814,name:"Ambon",desc:"Ibukota Maluku. Kota Musik Dunia.",size:"medium"},
 ternate:{lat:0.7933,lon:127.3842,name:"Ternate",desc:"Kota rempah di kaki Gunung Gamalama.",size:"small"},
 sorong:{lat:-0.8761,lon:131.2556,name:"Sorong",desc:"Gerbang menuju Raja Ampat.",size:"medium"},
 manokwari:{lat:-0.8615,lon:134.062,name:"Manokwari",desc:"Ibukota Papua Barat.",size:"small"},
 timika:{lat:-4.5297,lon:136.8853,name:"Timika",desc:"Pusat industri tambang Papua.",size:"small"},
 merauke:{lat:-8.4991,lon:140.4042,name:"Merauke",desc:"Kota paling timur di Indonesia.",size:"small"},
 pamekasan:{lat:-7.15,lon:113.48,name:"Pamekasan",desc:"Pulau Madura.",size:"small"},
 banda_aceh:{lat:5.5483,lon:95.3238,name:"Banda Aceh",desc:"Ibukota Provinsi Aceh. Serambi Mekkah.",size:"medium"},
 padang:{lat:-0.9492,lon:100.3543,name:"Padang",desc:"Ibukota Sumbar. Pusat budaya Minangkabau.",size:"medium"},
 pekanbaru:{lat:0.5071,lon:101.4478,name:"Pekanbaru",desc:"Ibukota Riau. Pusat ekonomi Sumatera.",size:"medium"},
 jambi:{lat:-1.6101,lon:103.6131,name:"Jambi",desc:"Ibukota Provinsi Jambi.",size:"small"},
 bengkulu:{lat:-3.7928,lon:102.2608,name:"Bengkulu",desc:"Kota bersejarah di barat Sumatera.",size:"small"},
 bandar_lampung:{lat:-5.45,lon:105.2667,name:"Bandar Lampung",desc:"Gerbang Sumatera dari Pulau Jawa.",size:"medium"},
 batam:{lat:1.0456,lon:104.0305,name:"Batam",desc:"Zona perdagangan bebas. Dekat Singapura.",size:"medium"},
 pangkal_pinang:{lat:-2.1293,lon:106.1135,name:"Pangkal Pinang",desc:"Ibukota Bangka Belitung.",size:"small"},
 serang:{lat:-6.12,lon:106.1503,name:"Serang",desc:"Ibukota Provinsi Banten.",size:"small"},
 tangerang:{lat:-6.1702,lon:106.6403,name:"Tangerang",desc:"Pusat industri dekat Jakarta.",size:"large"},
 bekasi:{lat:-6.2383,lon:106.9756,name:"Bekasi",desc:"Kota satelit megapolitan Jakarta.",size:"large"},
 bogor:{lat:-6.5971,lon:106.79,name:"Bogor",desc:"Kota Hujan. Kebun Raya Bogor.",size:"medium"},
 depok:{lat:-6.4025,lon:106.7942,name:"Depok",desc:"Pusat pendidikan UI.",size:"medium"},
 sukabumi:{lat:-6.9237,lon:106.9287,name:"Sukabumi",desc:"Kota di kaki Gunung Gede.",size:"small"},
 tasikmalaya:{lat:-7.3196,lon:108.2022,name:"Tasikmalaya",desc:"Sang Mutiara dari Priangan Timur.",size:"small"},
 purwokerto:{lat:-7.4214,lon:109.2302,name:"Purwokerto",desc:"Kota satria di Banyumas.",size:"small"},
 magelang:{lat:-7.4705,lon:110.2178,name:"Magelang",desc:"Kota militer dan dekat Borobudur.",size:"small"},
 surakarta:{lat:-7.5666,lon:110.8266,name:"Surakarta",desc:"Juga dikenal sebagai Solo. Pusat budaya Jawa.",size:"medium"},
 jember:{lat:-8.1721,lon:113.6995,name:"Jember",desc:"Kota karnaval di Jawa Timur.",size:"small"},
 banyuwangi:{lat:-8.2192,lon:114.3692,name:"Banyuwangi",desc:"The Sunrise of Java.",size:"small"},
 palangkaraya:{lat:-2.2083,lon:113.9167,name:"Palangkaraya",desc:"Ibukota Kalteng. Kota terluas di Indonesia.",size:"medium"},
 banjarmasin:{lat:-3.3167,lon:114.5901,name:"Banjarmasin",desc:"Kota Seribu Sungai.",size:"medium"},
 samarinda:{lat:-0.5022,lon:117.1536,name:"Samarinda",desc:"Ibukota Kaltim, di tepi Sungai Mahakam.",size:"medium"},
 tarakan:{lat:3.3069,lon:117.6333,name:"Tarakan",desc:"Kota minyak di Kalimantan Utara.",size:"small"},
 palu:{lat:-0.8917,lon:119.8707,name:"Palu",desc:"Ibukota Sulteng. Terletak di Teluk Palu.",size:"medium"},
 kendari:{lat:-3.9985,lon:122.5127,name:"Kendari",desc:"Ibukota Sulawesi Tenggara.",size:"small"},
 gorontalo:{lat:0.5435,lon:123.0568,name:"Gorontalo",desc:"Kota Serambi Madinah di Sulawesi.",size:"small"},
 mataram:{lat:-8.5833,lon:116.1167,name:"Mataram",desc:"Ibukota NTB di Pulau Lombok.",size:"medium"},
 kupang:{lat:-10.1772,lon:123.607,name:"Kupang",desc:"Ibukota NTT. Kota Karang.",size:"medium"},
 ambon:{lat:-3.6958,lon:128.1814,name:"Ambon",desc:"Ibukota Maluku. Kota Musik Dunia.",size:"medium"},
 ternate:{lat:0.7933,lon:127.3842,name:"Ternate",desc:"Kota rempah di kaki Gunung Gamalama.",size:"small"},
 sorong:{lat:-0.8761,lon:131.2556,name:"Sorong",desc:"Gerbang menuju Raja Ampat.",size:"medium"},
 manokwari:{lat:-0.8615,lon:134.062,name:"Manokwari",desc:"Ibukota Papua Barat.",size:"small"},
 timika:{lat:-4.5297,lon:136.8853,name:"Timika",desc:"Pusat industri tambang Papua.",size:"small"},
 merauke:{lat:-8.4991,lon:140.4042,name:"Merauke",desc:"Kota paling timur di Indonesia.",size:"small"},
jakarta:{lat:-6.21,lon:106.85,name:"Jakarta",desc:"Ibukota Indonesia. Pusat bisnis & politik.",landmark:"Monas, Bundaran HI"},
surabaya:{lat:-7.26,lon:112.75,name:"Surabaya",desc:"Kota terbesar kedua. Hub industri Jawa Timur.",landmark:"Tugu Pahlawan"},
bandung:{lat:-6.92,lon:107.62,name:"Bandung",desc:"Kota kreatif, pusat pendidikan Jawa Barat.",landmark:"Gedung Sate, Kawah Putih"},
yogyakarta:{lat:-7.80,lon:110.37,name:"Yogyakarta",desc:"Kota budaya, rumah Borobudur & Prambanan.",landmark:"Malioboro, Keraton"},
medan:{lat:3.60,lon:98.67,name:"Medan",desc:"Ibukota Sumatera Utara.",landmark:"Danau Toba, Istana Maimun"},
bali:{lat:-8.34,lon:115.09,name:"Bali",desc:"Pulau Dewata, destinasi wisata dunia.",landmark:"Tanah Lot, Ubud"},
makassar:{lat:-5.15,lon:119.43,name:"Makassar",desc:"Gerbang Indonesia Timur.",landmark:"Pantai Losari, Fort Rotterdam"},
semarang:{lat:-6.97,lon:110.42,name:"Semarang",desc:"Ibukota Jawa Tengah.",landmark:"Lawang Sewu"},
palembang:{lat:-2.98,lon:104.78,name:"Palembang",desc:"Ibukota Sumatera Selatan.",landmark:"Jembatan Ampera"},
malang:{lat:-7.98,lon:112.63,name:"Malang",desc:"Kota sejuk di Jawa Timur.",landmark:"Gunung Bromo"},
manado:{lat:1.47,lon:124.84,name:"Manado",desc:"Ibukota Sulawesi Utara.",landmark:"Bunaken"},
jayapura:{lat:-2.53,lon:140.72,name:"Jayapura",desc:"Ibukota Papua.",landmark:"Teluk Jayapura"},
pontianak:{lat:0.0,lon:109.33,name:"Pontianak",desc:"Kota di garis khatulistiwa.",landmark:"Tugu Khatulistiwa"},
balikpapan:{lat:-1.27,lon:116.83,name:"Balikpapan",desc:"Kota minyak Kalimantan Timur.",landmark:"Pantai Manggar"},
denpasar:{lat:-8.65,lon:115.22,name:"Denpasar",desc:"Ibukota Provinsi Bali.",landmark:"Pasar Badung"},
lombok:{lat:-8.57,lon:116.35,name:"Lombok",desc:"Pulau eksotis NTB.",landmark:"Gunung Rinjani"}
};

// === HEIGHTMAP GENERATOR ===
function generateHeightmap(w,h,img){
 const cv=document.createElement('canvas');cv.width=w;cv.height=h;
 const c=cv.getContext('2d');
 c.drawImage(img,0,0,w,h);

 const tmp=document.createElement('canvas');tmp.width=w;tmp.height=h;
 const tc=tmp.getContext('2d');
 tc.filter='blur(2px)';
 tc.drawImage(cv,0,0);
 c.clearRect(0,0,w,h);
 c.drawImage(tmp,0,0);

 const imgData=c.getImageData(0,0,w,h).data;
 const noise=new SimplexNoise();
 const hm=new Float32Array(w*h);

 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const i=(y*w+x);
  let land=imgData[i*4]/255;
  if(land<0.05){hm[i]=-0.1;continue}
  let elev=land*0.3;
  elev+=noise.noise2D(x*0.02,y*0.02)*0.15;
  elev+=noise.noise2D(x*0.05,y*0.05)*0.08;
  elev+=noise.noise2D(x*0.1,y*0.1)*0.04;
  elev=Math.max(0.02,elev);
  hm[i]=elev;
 }
 return{data:hm,width:w,height:h};
}

// === MAIN SCENE ===
export class TerrainScene{
 constructor(container){
  this.container=container;
  this.clock=new THREE.Clock();
  this.cityMeshes=[];
  this.selectedCity=null;
  this.raycaster=new THREE.Raycaster();
  this.mouse=new THREE.Vector2();
  this.flyTarget=null;
  this.scanLine=0;
  this.init();
 }

 init(){
  // Renderer
  this.renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
  this.renderer.setSize(this.container.clientWidth,this.container.clientHeight);
  this.renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
  this.renderer.setClearColor(0x020508);
  this.container.appendChild(this.renderer.domElement);

  // Scene
  this.scene=new THREE.Scene();
  this.scene.fog=new THREE.FogExp2(0x020508,0.008);

  // Camera
  this.camera=new THREE.PerspectiveCamera(45,this.container.clientWidth/this.container.clientHeight,0.1,1000);
  this.camera.position.set(0,25,30);

  // Controls
  this.controls=new OrbitControls(this.camera,this.renderer.domElement);
  this.controls.enableDamping=true;
  this.controls.dampingFactor=0.05;
  this.controls.maxPolarAngle=Math.PI/2.2;
  this.controls.minDistance=8;
  this.controls.maxDistance=80;
  this.controls.target.set(0,0,0);
  this.controls.addEventListener('start', () => { this.flyTarget = null; });

  // Lights
  const amb=new THREE.AmbientLight(0x334466,0.5);
  this.scene.add(amb);
  const dir=new THREE.DirectionalLight(0x00f0ff,0.4);
  dir.position.set(10,20,10);
  this.scene.add(dir);
  const pt=new THREE.PointLight(0x00f0ff,0.6,100);
  pt.position.set(0,15,0);
  this.scene.add(pt);

    const img = new Image();
  img.src = '/static/indo_mask.png';
  img.onload = () => {
   this.buildTerrain(img);
   this.buildWater();
   this.buildGrid();
   this.buildCities();
   this.buildParticles();
   this.buildScanPlane();
  };

  window.addEventListener('resize',()=>this.onResize());
  this.container.addEventListener('click',e=>this.onClick(e));

  this.animate();
 }

 // Coordinate conversion: lon/lat -> scene x/z
 geoToScene(lon,lat){
  const cx=118,cy=-2;// center of Indonesia
  return{x:(lon-cx)*1.0,z:-(lat-cy)*1.0};
 }

 buildTerrain(img){
  const hm=generateHeightmap(512,256,img);
  const W=48,H=20;// degrees span
  const geo=new THREE.PlaneGeometry(W,H,511,255);
  geo.rotateX(-Math.PI/2);

  const pos=geo.attributes.position;
  for(let i=0;i<pos.count;i++){
   const ix=i%512, iy=Math.floor(i/512);
   const h=hm.data[iy*512+ix];
   pos.setY(i,h>0?h*2:h*0.3);
  }
  geo.computeVertexNormals();

  // Custom shader material for holographic terrain
  const mat=new THREE.ShaderMaterial({
   uniforms:{
    uTime:{value:0},
    uScan:{value:0},
    uHighlight:{value:new THREE.Vector3(999,999,999)}
   },
   vertexShader:`
    varying vec3 vPos;varying vec3 vNormal;varying float vHeight;
    void main(){
     vPos=position;vNormal=normal;vHeight=position.y;
     gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);
    }`,
   fragmentShader:`
    uniform float uTime;uniform float uScan;uniform vec3 uHighlight;
    varying vec3 vPos;varying vec3 vNormal;varying float vHeight;
    void main(){
     if(vHeight<0.05){
      // Ocean
      float wave=sin(vPos.x*2.0+uTime*2.0)*0.5+0.5;
      float g=sin(floor(vPos.x*1.5)*3.14)*0.5+sin(floor(vPos.z*1.5)*3.14)*0.5;
      vec3 col=mix(vec3(0.0,0.04,0.08),vec3(0.0,0.08,0.15),wave*0.3+g*0.1);
      gl_FragColor=vec4(col,1.0);
      return;
     }
     // Land - holographic height coloring
     float h=clamp(vHeight/1.0,0.0,1.0);
     vec3 low=vec3(0.0,0.1,0.05);    // dark green
     vec3 mid=vec3(0.0,0.3,0.2);      // bright green/cyan
     vec3 high=vec3(0.0,1.0,0.8);    // cyan peaks
     vec3 peak=vec3(0.5,1.0,0.9);    // white peaks
     vec3 col;
     if(h<0.3)col=mix(low,mid,h/0.3);
     else if(h<0.6)col=mix(mid,high,(h-0.3)/0.3);
     else col=mix(high,peak,(h-0.6)/0.4);

     // Edge glow
     float edge=1.0-abs(dot(vNormal,vec3(0,1,0)));
     col+=vec3(0.0,1.0,0.8)*edge*0.5;

     // Grid overlay
     float gx=smoothstep(0.92,1.0,cos(vPos.x*3.14159*2.0));
     float gz=smoothstep(0.92,1.0,cos(vPos.z*3.14159*2.0));
     col+=vec3(0.0,0.9,1.0)*(gx+gz)*0.06;

     // Scan line
     float scanDist=abs(vPos.x-uScan);
     float scanGlow=exp(-scanDist*2.0)*0.5;
     col+=vec3(0.0,1.0,1.0)*scanGlow;

     // City highlight
     float dist=length(vPos.xz-uHighlight.xz);
     col+=vec3(0.0,1.0,0.8)*exp(-dist*2.0)*0.4;

     // Fresnel glow
     col*=0.8+sin(uTime+vPos.x*0.5)*0.1;

     gl_FragColor=vec4(col,1.0);
    }`,
   side:THREE.DoubleSide
  });

  this.terrain=new THREE.Mesh(geo,mat);
  this.terrain.position.set(0,0,0);
  this.scene.add(this.terrain);
  this.terrainMat=mat;
 }

 buildWater(){
  const geo=new THREE.PlaneGeometry(60,30,1,1);
  geo.rotateX(-Math.PI/2);
  const mat=new THREE.MeshBasicMaterial({
   color:0x001520,transparent:true,opacity:0.7
  });
  const water=new THREE.Mesh(geo,mat);
  water.position.y=-0.1;
  this.scene.add(water);
 }

 buildGrid(){
  const gridGroup=new THREE.Group();
  const mat=new THREE.LineBasicMaterial({color:0x00ffff,transparent:true,opacity:0.04});

  // Longitude lines
  for(let lon=95;lon<=141;lon+=2){
   const p=this.geoToScene(lon,0);
   const g=new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(p.x,-0.05,-12),new THREE.Vector3(p.x,-0.05,12)
   ]);
   gridGroup.add(new THREE.Line(g,mat));
  }
  // Latitude lines
  for(let lat=-11;lat<=7;lat+=2){
   const p=this.geoToScene(118,lat);
   const g=new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(-25,-0.05,p.z),new THREE.Vector3(25,-0.05,p.z)
   ]);
   gridGroup.add(new THREE.Line(g,mat));
  }
  this.scene.add(gridGroup);

  // Border frame
  const borderMat=new THREE.LineBasicMaterial({color:0x00ffff,transparent:true,opacity:0.15});
  const bpts=[
   new THREE.Vector3(-24,-0.02,-10),new THREE.Vector3(24,-0.02,-10),
   new THREE.Vector3(24,-0.02,10),new THREE.Vector3(-24,-0.02,10),
   new THREE.Vector3(-24,-0.02,-10)
  ];
  const bg=new THREE.BufferGeometry().setFromPoints(bpts);
  this.scene.add(new THREE.Line(bg,borderMat));
 }

 buildCities(){
     for(const[key,city]of Object.entries(CITIES)){
    const p=this.geoToScene(city.lon,city.lat);
    const cityGroup = new THREE.Group();
    cityGroup.position.set(0,0,0);
    cityGroup.userData = {cityKey:key, size:city.size||"large", ...city};

    // Marker pillar
    const pillarGeo=new THREE.CylinderGeometry(0.03,0.03,1.5,8);
    const pillarMat=new THREE.MeshBasicMaterial({color:0x00ffff,transparent:true,opacity:0.4});
    const pillar=new THREE.Mesh(pillarGeo,pillarMat);
    pillar.position.set(p.x,0.75,p.z);
    cityGroup.add(pillar);

    // Top dot
    const dotGeo=new THREE.SphereGeometry(0.15,8,8);
    const dotMat=new THREE.MeshBasicMaterial({color:0x00ff33});
    const dot=new THREE.Mesh(dotGeo,dotMat);
    dot.position.set(p.x,1.6,p.z);
    dot.userData={cityKey:key,...city};
    cityGroup.add(dot);
    this.cityMeshes.push(dot);

    // Pulse ring
    const ringGeo=new THREE.RingGeometry(0.2,0.35,16);
    const ringMat=new THREE.MeshBasicMaterial({color:0x00ffff,transparent:true,opacity:0.3,side:THREE.DoubleSide});
    const ring=new THREE.Mesh(ringGeo,ringMat);
    ring.rotation.x=-Math.PI/2;
    ring.position.set(p.x,0.1,p.z);
    ring.userData.pulsePhase=Math.random()*Math.PI*2;
    cityGroup.add(ring);

    // Label sprite
    const cv=document.createElement("canvas");cv.width=256;cv.height=64;
    const ctx=cv.getContext("2d");
    ctx.fillStyle="rgba(0,255,255,0.9)";
    ctx.font="bold 22px 'Share Tech Mono',monospace";
    ctx.textAlign="center";
    ctx.fillText("["+city.name.toUpperCase()+"]",128,40);
    const tex=new THREE.CanvasTexture(cv);
    const spriteMat=new THREE.SpriteMaterial({map:tex,transparent:true,opacity:0.8});
    const sprite=new THREE.Sprite(spriteMat);
    sprite.position.set(p.x,2.2,p.z);
    sprite.scale.set(3,0.75,1);
    cityGroup.add(sprite);

    this.scene.add(cityGroup);
   }
 }

 buildParticles(){
  const count=300;
  const geo=new THREE.BufferGeometry();
  const positions=new Float32Array(count*3);
  for(let i=0;i<count;i++){
   positions[i*3]=(Math.random()-0.5)*60;
   positions[i*3+1]=Math.random()*15;
   positions[i*3+2]=(Math.random()-0.5)*30;
  }
  geo.setAttribute('position',new THREE.BufferAttribute(positions,3));
  const mat=new THREE.PointsMaterial({color:0x00ffff,size:0.08,transparent:true,opacity:0.4});
  this.particles=new THREE.Points(geo,mat);
  this.scene.add(this.particles);
 }

 buildScanPlane(){
  const geo=new THREE.PlaneGeometry(0.15,25);
  const mat=new THREE.MeshBasicMaterial({color:0x00ffff,transparent:true,opacity:0.15,side:THREE.DoubleSide});
  this.scanMesh=new THREE.Mesh(geo,mat);
  this.scanMesh.position.set(-24,2,0);
  this.scanMesh.rotation.y=0;
  this.scene.add(this.scanMesh);
 }

 onClick(e){
  const rect=this.container.getBoundingClientRect();
  this.mouse.x=((e.clientX-rect.left)/rect.width)*2-1;
  this.mouse.y=-((e.clientY-rect.top)/rect.height)*2+1;
  this.raycaster.setFromCamera(this.mouse,this.camera);
  const hits=this.raycaster.intersectObjects(this.cityMeshes);
  if(hits.length>0){
   const city=hits[0].object.userData;
   this.selectedCity=city;
   this.flyTo(city.lon,city.lat);
   if(this.onCitySelect)this.onCitySelect(city);
  }
 }

 flyTo(lon,lat){
  const p=this.geoToScene(lon,lat);
  this.flyTarget={x:p.x,z:p.z};
  if(this.terrainMat){
   this.terrainMat.uniforms.uHighlight.value.set(p.x,0,p.z);
  }
 }

 flyToCity(cityKey){
  const city=CITIES[cityKey];
  if(city){
   this.flyTo(city.lon,city.lat);
   this.selectedCity={cityKey,...city};
   if(this.onCitySelect)this.onCitySelect(this.selectedCity);
  }
 }

 onResize(){
  const w=this.container.clientWidth,h=this.container.clientHeight;
  this.camera.aspect=w/h;
  this.camera.updateProjectionMatrix();
  this.renderer.setSize(w,h);
 }

 animate(){
  requestAnimationFrame(()=>this.animate());
  const t=this.clock.getElapsedTime();

  // Update uniforms
  if(this.terrainMat){
   this.terrainMat.uniforms.uTime.value=t;
   this.scanLine=(Math.sin(t*0.3)*0.5+0.5)*48-24;
   this.terrainMat.uniforms.uScan.value=this.scanLine;
  }

  // Scan plane
  if(this.scanMesh){
   this.scanMesh.position.x=this.scanLine;
  }

  // Fly-to animation
  if(this.flyTarget){
   const target=new THREE.Vector3(this.flyTarget.x,8,this.flyTarget.z+10);
   this.camera.position.lerp(target,0.02);
   const lookAt=new THREE.Vector3(this.flyTarget.x,0,this.flyTarget.z);
   this.controls.target.lerp(lookAt,0.02);
  }

  // Particles drift
  if(this.particles){
   const pa=this.particles.geometry.attributes.position.array;
   for(let i=0;i<pa.length;i+=3){
    pa[i+1]+=Math.sin(t+i)*0.003;
    if(pa[i+1]>15)pa[i+1]=0;
   }
   this.particles.geometry.attributes.position.needsUpdate=true;
  }

  // City marker pulse
  this.scene.traverse(obj=>{
   if(obj.userData&&obj.userData.pulsePhase!==undefined){
    const s=1+Math.sin(t*2+obj.userData.pulsePhase)*0.3;
    obj.scale.set(s,s,s);
    obj.material.opacity=0.2+Math.sin(t*2+obj.userData.pulsePhase)*0.15;
   }
  });

  
  this.controls.update();
  
  // LOD logic: hide small cities if camera is too high
  const camDist = this.camera.position.y;
  this.scene.traverse(obj=>{
   if(obj.isGroup && obj.userData && obj.userData.size){
    if(obj.userData.size === "small" && camDist > 12) {
      obj.visible = false;
    } else {
      obj.visible = true;
    }
   }
  });

  this.renderer.render(this.scene,this.camera);
 }
}

export{CITIES};
