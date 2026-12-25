#:package NosCore.Algorithm@15.0.1
#:property PublishAot=false
using System.IO.Compression;
using NosCore.Algorithm.MonsterStatService; using NosCore.Algorithm.MateHpService; using NosCore.Algorithm.MateMpService;
using NosCore.Algorithm.DodgeChanceService; using NosCore.Algorithm.MonsterLevelDamageService; using NosCore.Algorithm.UpgradeBonusService;
var ms=new MonsterStatService(new MateHpService(),new MateMpService());
var mon=new Dictionary<int,Dictionary<string,string[]>>(); Dictionary<string,string[]> cur=null;
foreach(var l in File.ReadLines(args[1])){var p=("\t"+l.Trim()).Split('\t'); if(p.Length<3)continue; if(p[1]=="VNUM"){cur=new();mon[int.Parse(p[2])]=cur;} if(cur!=null)cur.TryAdd(p[1],p);}
using var sr=new StreamReader(new GZipStream(File.OpenRead(args[0]),CompressionMode.Decompress));
var H=sr.ReadLine().Split(','); int I(string n)=>Array.IndexOf(H,n);
double[,] B={{1,1,1,1,1},{1.3,1,2,1,1.5},{1.3,2,1,1.5,1},{1.3,1.5,1,1,3},{1.3,1,1.5,3,1}};
var ub=new UpgradeBonusService(); var dc=new DodgeChanceService(); var ld=new MonsterLevelDamageService();
Console.WriteLine("kind,vnum,lvl,race,cls,elem,erate,up,dup,min,max,def,resist,tlevel,telem,lo,hi,clo,chi,extra,hitrate,dodge,pmiss,critc,critr,mode,damage,buffs,mbuffs,dist,alive,hero,skill,lvl0,map,mlv,file,tvnum,tkind2,hppct,hp,maxhp");
while(sr.ReadLine() is {} line){var f=line.Split(','); string G(string n)=>f[I(n)]; int N(string n)=>int.TryParse(f[I(n)],out var v)?v:0;
 if(!mon.TryGetValue(N("mvnum"),out var m))continue;
 byte b(string k,int i)=>byte.Parse(m[k][i]); int n(string k,int i)=>int.Parse(m[k][i]);
 byte race=b("RACE",2),lvl0=b("LEVEL",2),wl0=b("WEAPON",2),cls=b("ZSKILL",2); int ml=N("mlv"); byte lvl=ml>0?(byte)ml:lvl0; byte wl=(byte)Math.Clamp(wl0+lvl-lvl0,1,99); var ac=(MonsterAttackClass)cls;
 int min=ms.GetMinimumDamage(race,lvl,wl,ac)+n("WEAPON",4),max=ms.GetMaximumDamage(race,lvl,wl,ac)+n("WEAPON",5),hr=ms.GetHitRate(race,lvl,wl,ac)+n("WEAPON",6);
 int cc=4+n("WEAPON",7),cr=70+n("WEAPON",8),up=n("WINFO",4),el=n("ATTRIB",2),er=n("ATTRIB",3);
 int def=N(cls==0?"def":cls==1?"ddef":"mdef"),dodge=N(cls==0?"dodge":"ddodge"),dup=N("dup"),tl=N("tlevel"); bool P=G("tkind")=="P";
 int res=el==0?0:N(new[]{"","fire","water","light","dark"}[el]); int te=N("elem");
 long Hit(int a,bool crit){double A=a,D=a+lvl-tl;double d=def;int lead=up-dup;
  if(lead<0)d+=(int)(d*ub.GetUpgradeBonus(-lead)); else {D+=(int)(D*ub.GetUpgradeBonus(lead));A+=(int)(A*ub.GetUpgradeBonus(lead));}
  D-=d; if(crit)D+=(int)(Math.Max(0,D)*(cr/100.0)); double E=el==0?0:Math.Max(0,(A+100)*er/100.0*(100-res)/100*B[el,Math.Min(te,4)]);
  long r=(long)Math.Max(0,D)+(int)E; return r;}
 long X(long v,bool hi)=>(v<5?(hi?5:1):v)+(P?ld.GetExtraDamage(lvl):0);
 Console.WriteLine(string.Join(",",G("tkind"),N("mvnum"),lvl,race,cls,el,er,up,dup,min,max,def,res,tl,te,X(Hit(min,false),false),X(Hit(max,false),true),X(Hit(min,true),false),X(Hit(max,true),true),P?ld.GetExtraDamage(lvl):0,hr,dodge,cls==2?0:Math.Round(dc.GetDodgeChance(dodge,hr),1),cc,cr,G("hitmode"),G("damage"),G("buffs"),G("mbuffs"),G("dist"),G("alive"),N("thero"),G("skill"),lvl0,G("map"),ml,G("file"),G("tvnum"),G("tkind"),G("hppct"),G("hp"),G("maxhp")));
}
