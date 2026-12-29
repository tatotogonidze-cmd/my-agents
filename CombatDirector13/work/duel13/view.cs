using System;using System.Drawing;using System.Drawing.Imaging;using System.IO;using System.Runtime.InteropServices;using System.Drawing.Drawing2D;
struct V{
 public double x,y,z;
 public V(double a,double b,double c){x=a;y=b;z=c;}
 public static V operator +(V a,V b){return new V(a.x+b.x,a.y+b.y,a.z+b.z);}
 public static V operator -(V a,V b){return new V(a.x-b.x,a.y-b.y,a.z-b.z);}
 public static V operator *(V a,double v){return new V(a.x*v,a.y*v,a.z*v);}
 public double D(V b){return x*b.x+y*b.y+z*b.z;}
 public V U(){return this*(1/Math.Sqrt(D(this)+1e-25));}
 public V C(V b){return new V(y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x);}
}
class Shot{
 const int W=1280,H=720,N=W*H;static int[] pixels=new int[N],ground=new int[N];static float[] depth=new float[N];
 static V X=new V(1,0,0),Y=new V(0,1,0),Z=new V(0,0,1),R,U,F;
 static double sc,focus;static V[] P=new V[630];static double t;static int[] idx={0,5,7,10,13,17,19,22,27,30};static int[] pick={0,1,6,4,0};static int startId,stopId;static V center;static double progress;
 static double[] cx={0,-4.35},cz={0,3.15};
 static string[] events=File.ReadAllLines("outputs/CombatDirector13/events.csv");
 static bool lead(int i){return Array.IndexOf(idx,i)>=0;}
 static V[] impact=new V[events.Length];
static int cam;
 static int[] races={0,2,2,1,1,1,2,2,0,1,1,0,0,2,0,1,0,0,2,2,0,1,0,1,2,1,2,1,2,0};
 static int[] countsAtTime(){int[] c={10,10,10};for(int j=0;j<n;j++)if(t*60+.001>=hits[j])c[races[losers[j]]]--;return c;}
 static string victory(){int[] c=countsAtTime();return (c[0]>0?"ადამიანების":c[1]>0?"ორკების":"გნომების")+" გამარჯვება";}
 static string[] data=File.ReadAllLines("outputs/CombatDirector13/finals.csv");
 static int n=data.Length-1;
 static int[] wins=new int[n],losers=new int[n],hits=new int[n],begin=new int[n];
 static double[] dx=new double[n],dz=new double[n];static V[] origin=new V[n];
 static string[] titles=new string[n];
 static void load(){
 string[] race={"ადამიანი","ორკი","გნომი"};
 for(int j=0;j<n;j++){
 string[] a=data[j+1].Split(',');var ci=System.Globalization.CultureInfo.InvariantCulture;
 wins[j]=int.Parse(a[1]);losers[j]=int.Parse(a[2]);hits[j]=int.Parse(a[7]);begin[j]=int.Parse(a[5])-60;
 dx[j]=double.Parse(a[11],ci);dz[j]=double.Parse(a[13],ci);
 origin[j]=new V(double.Parse(a[8],ci),0,double.Parse(a[10],ci));
 titles[j]=race[int.Parse(a[3])]+"  #"+wins[j]+"   →   "+race[int.Parse(a[4])]+"  #"+losers[j];
 }} static int frameAt(int i){if(cam==0)return i*2;int h=hits[cam-1],s=begin[cam-1]-12;return Math.Min(s+2*i,h-30)+Math.Max(0,i-(h-30-s)/2);}
 static int[] saved=new int[N];
 static double visible(int i){
 if(cam==0){for(int j=0;j<n;j++)if(losers[j]==i)return Math.Max(0,Math.Min(1,(hits[j]+84-60*t)/24));return 1;}
 return (i==wins[cam-1]||i==losers[cam-1])?1:0;


 }
 static void participant(int i){
 double a=visible(i);
 if(a<=0)return;
 if(a<1)Array.Copy(pixels,saved,N);
 fighter(i);
 if(a<1)for(int j=0;j<N;j++)if(pixels[j]!=saved[j]){
 int x=pixels[j],y=saved[j];
 pixels[j]=rgb((x>>16)*a+(y>>16)*(1-a),((x>>8)&255)*a+((y>>8)&255)*(1-a),(x&255)*a+(y&255)*(1-a));}
 }
 static int rgb(double r,double g,double b){return (Math.Min(255,(int)r)<<16)+(Math.Min(255,(int)g)<<8)+Math.Min(255,(int)b);}
 static V project(V p){p=p-center-Y*focus;return new V(640+sc*p.D(R),348-sc*p.D(U),p.D(F)*sc);}
 static void cap(V A,V B,double rad,int col){
 V a=project(A),b=project(B),v=b-a;double r=rad*sc,rr=r*r,dd=v.D(v),h=v.x*v.x+v.y*v.y;
 int y0=Math.Max(0,(int)(Math.Min(a.y,b.y)-r)),y1=Math.Min(H-1,(int)(Math.Max(a.y,b.y)+r)),x0=Math.Max(0,(int)(Math.Min(a.x,b.x)-r)),x1=Math.Min(W-1,(int)(Math.Max(a.x,b.x)+r));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 double i=x-a.x,j=y-a.y,u=h<1e-9?0:(i*v.x+j*v.y)/h,dx=i-v.x*u,dy=j-v.y*u;
 double rem=rr-dx*dx-dy*dy;if(rem<0)continue;
 if(h>1e-9)u+=v.z*Math.Sqrt(rem/(h*dd));
 if(u<0 || u>1 || h<=1e-9)u=h<=1e-9?(v.z>0?1:0):Math.Max(0,Math.Min(1,u));
 dx=i-v.x*u;dy=j-v.y*u;rem=rr-dx*dx-dy*dy;if(rem<0)continue;
 double dz=Math.Sqrt(rem),z=a.z+u*v.z+dz;int k=y*W+x;if(z<depth[k])continue;depth[k]=(float)z;
 dx/=r;dy/=r;dz/=r;
 double light=.37+.63*Math.Max(0,-.42*dx-.77*dy+.46*dz)+.24*Math.Max(0,.8*dx-.45*dy);
 double spec=Math.Max(0,-.244*dx-.45*dy+.856*dz);spec*=spec;spec*=spec;spec*=spec;spec*=spec;spec*=spec;
 double rim=(1-dz)*(1-dz)*(1-.6*dy),shine=spec*59;
 pixels[k]=rgb((col>>16)*light+shine+rim*35,((col>>8)&255)*light+shine+rim*53,(col&255)*light+shine+rim*65);
 }}
 static void ball(V a,double r,int c){cap(a,a,r,c);}
 static V mix(V a,V b,double f){return a+(b-a)*f;}
 static void band(V a,V b,double u,double v,double r,int c){cap(mix(a,b,u),mix(a,b,v),r,c);}
 static void shadow(V a,double w,double h,double alpha){
 V b=project(new V(a.x,0,a.z));double xw=sc*w,yh=sc*h;
 for(int y=Math.Max(0,(int)(b.y-yh));y<=Math.Min(H-1,b.y+yh);y++)for(int x=Math.Max(0,(int)(b.x-xw));x<=Math.Min(W-1,b.x+xw);x++){
 double u=(x-b.x)/xw,v=(y-b.y)/yh,f=1-Math.Min(1,u*u+v*v);int k=y*W+x,c=pixels[k];f=1-alpha*f*f;
 pixels[k]=rgb((c>>16)*f,((c>>8)&255)*f,(c&255)*f);}}
 static void floor(){
 if(cam==0){focus=new double[]{1.15,.83}[cam];center=new V(cx[cam],0,cz[cam]);startId=0;stopId=cam==0?30:15;
 double theta=new double[]{1.57,1.54}[cam],e=new double[]{.70,.58}[cam];
 R=new V(Math.Cos(theta),0,-Math.Sin(theta));F=new V(Math.Sin(theta)*Math.Cos(e),Math.Sin(e),Math.Cos(theta)*Math.Cos(e));U=F.C(R);sc=new double[]{56,100}[cam];
 }else{
 int j=cam-1;startId=0;stopId=30;focus=1.08;sc=206;
 V D=new V(dx[j],0,dz[j]);center=origin[j]-D*.825;
 R=(D+D.C(Y)*.52).U()*(lead(wins[j])?-1:1);F=(R.C(Y)+Y*.28).U();U=F.C(R);
 }
 double baseY=project(X*0).y;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 double a=(x-640)/sc,b=(y-baseY)/sc/F.y,l=Math.Sqrt(a*a+b*b),f=Math.Max(0,1-(l/(cam==0?13:5))),shade=15+22*f+6.0*y/H;
 double u=a*R.x-b*R.z,v=a*R.z+b*R.x;
 if(cam==0){
 double edge=Math.Max(Math.Abs(v)/9.25,Math.Abs(u)/7.1);
 if(Math.Abs(edge-.975)<.0025||Math.Abs(edge-.994)<.003)shade+=24;
 if(Math.Abs(l-2.68)<.015||Math.Abs(l-2.82)<.013)shade+=10;
 if(Math.Abs(l-.59)<.009)shade+=16;
 if(Math.Abs(Math.Abs(v)-8.82)<.088&&Math.Abs(u*1.7-Math.Round(u*1.7))<.17)shade+=16;
 shade+=2*Math.Sin(u*77+Math.Cos(v*41))*Math.Cos(v*100);
 }else if(Math.Abs(l-2.92)<.018||Math.Abs(l-2.99)<.006)shade+=17;
 if(cam==0 && (Math.Abs(v)>9.25||Math.Abs(u)>7.1))shade*=.65;
 if(Math.Abs(u-Math.Round(u))<.004||Math.Abs(v-Math.Round(v))<.004)shade+=4;
 double h=x/1280.0,L=Math.Max(0,1-h*1.9),D=Math.Max(0,1-(1-h)*1.9);
 shade*=1-.4*(L*L+D*D);
 ground[y*W+x]=rgb(shade*(.68+.85*L),shade*1.06+3+D*7,shade*(1.36+.41*D)+6);
 }}
 static void fighter(int i){
 V[] p=new V[21];Array.Copy(P,21*i,p,0,21);bool team=lead(i);
 int dark=0x172637,joint=0x304358,iron=0x748697,trim=0xe4e4cf,c=team?0x28e6d6:i%2==1?0xff6840:0xffae43,b=team?0x107578:i%2==1?0xaf3823:0xc55621,high=team?0x99ffed:0xffcc74;
 int race=new int[]{0,2,2,1,1,1,2,2,0,1,1,0,0,2,0,1,0,0,2,2,0,1,0,1,2,1,2,1,2,0}[i];c=new int[]{0x47cfff,0x96db41,0xff9c31}[race];b=new int[]{0x176cad,0x527b1e,0xae4215}[race];high=0xffe9aa;
 V Y=p[20],Z=p[17].C(Y),X=p[17],legZ=p[18].C(Y); V H0=p[0],ch=p[1],head=p[2],up=(ch-H0).U(),f=up.C(Z);
 cap(p[7],p[10],.114,joint);cap(H0,ch,.123,dark);
 band(H0,ch,.29,.4,.139,b);band(H0,ch,.16,.20,.15,dark);ball(H0+f*.14+up*.08,.028,trim);
 cap(ch,head,.079,dark);cap(p[3],p[4],.077,joint);ball(ch,new double[]{.16,.203,.168}[race],c);
 cap(ch+up*.08+Z*.084,ch+up*.08-Z*.084,.083,c);
 ball(ch+f*.132,.026,high);
 for(int a=0;a<2;a++){
 int j=7+3*a;V thigh=p[j],knee=p[j+1],ankle=p[j+2],toe=ankle+(p[18]*(a==0?.146:.085)+legZ*(a==0?.006:-.086));
 cap(thigh,knee,.088,joint);band(thigh,knee,.27,.64,.097,dark);
 band(thigh,knee,.34,.56,.099,b);cap(knee,ankle,.066,dark);
 ball(knee,.085,joint);ball(knee+f*.045,.059,iron);
 band(knee,ankle,.28,.72,.078,joint);band(knee,ankle,.29,.31,.081,c);
 V sole=ankle-Y*.046;cap(sole,toe-Y*.046,.049,0x101925);cap(ankle-Y*.014,toe-Y*.031,.061,dark);ball(ankle,.071,joint);
 V sh=p[3+a],el=p[a==0?13:5],w=p[a==0?14:6];
 cap(sh,el,.067,dark);cap(el,w,.059,dark);ball(el,.071,iron);
 ball(sh,team?.089:.102,b);ball(sh+up*.025,.099,c);
 band(el,w,.25,.68,.072,c);band(el,w,.72,.76,.065,trim);ball(w,.069,dark);
 if(a==1){cap(w+up*.022,w-up*.027,.057,joint);ball(w+f*.033,.041,b);}
 }
 if(race==1){
 // brow, ears, tusks, iron jaw and riveted pauldrons
 ball(head,.154,0x6b9545);
 cap(head+f*.069-up*.032,head+f*.095-up*.071,.109,0x8dad56);
 cap(head+up*.05+f*.113-Z*.07,head+up*.05+f*.113+Z*.07,.042,0x436132);
 for(int j=-1;j<=1;j+=2){
 V q=head+Z*(.128*j);
 cap(q,q+Z*(.101*j)+up*.068-f*.047,.034,0x659047);
 V tusk=head+f*.162-up*.079+Z*(.075*j);
 cap(tusk,tusk+f*.034+up*.069,.017,0xffe3af);
 cap(tusk+f*.034+up*.069,tusk+f*.048+up*.092,.008,0xfff5cc);
 ball(head+f*.149+Z*(.063*j)+up*.014,.018,0xffbe34);
 V sh=p[j==1?3:4];ball(sh,.128,b);
 for(int k=-1;k<=1;k++)cap(sh+up*.091+f*(k*.058),sh+up*.171+f*(k*.092),.019,iron);
 }
 cap(head+up*.139-f*.059,head+up*.148+f*.041,.036,0x402421);
 }else if(race==2){
 ball(head,.138,0xbc7649);
 cap(head+up*.077-f*.041,head+up*.077+f*.043,.125,iron);
 cap(head+up*.058+f*.108+Z*.101,head+up*.058+f*.108-Z*.101,.034,0xffc364);
 for(int j=-1;j<=1;j+=2){
 V q=head+up*.061+Z*(.122*j);cap(q,q+up*.086+Z*(.065*j)-f*.062,.026,0xffd481);
 ball(head+f*.126+Z*(j*.052)+up*.011,.018,dark);
 }
 ball(head+f*.143,.032,0xfcb676);
 for(int j=-3;j<=3;j++){
 V q=head+f*.118+Z*(j*.03)-up*.042;
 V e=q+f*.063-up*(.19-.026*Math.Abs(j));
 cap(q,e,.031,j%2==0?0xbe5b25:0x873615);ball(e,.026,0xe9a441);
 }
 }else{
 ball(head,.132,joint);
 cap(head+up*.065+f*.046,head+up*.075-f*.056,.087,b);
 cap(head+f*.092+Z*.064,head+f*.092-Z*.064,.055,0x091421);
 cap(head+f*.139+Z*.052+up*.008,head+f*.139-Z*.052+up*.008,.011,high);
 ball(head+f*.078-up*.068,.054,dark);
 cap(head+up*.147,head+up*.222-f*.109,.023,c);cap(head+up*.222-f*.109,head+up*.163-f*.185,.016,c);
 for(int j=-1;j<=1;j+=2)ball(head+Z*(.127*j),.035,iron);
 }
 V A=p[15],B=p[16],g=p[14],axis=(B-A).U();
 V tangent=Z.C(axis),h=g+axis*.144;
 cap(A,h,.013,dark);cap(h-tangent*.064,h+tangent*.064,.016,0xecc173);
 cap(h,B,cam==0?.022:.014,0xefffff);cap(h+Z*.008,B-axis*.058+Z*.008,.005,iron);
 ball(A,.013,high);
 if(team){V w0=p[6],n=p[19],cen=w0+n*.125,S=n.C(Y);
 cap(w0,cen,.018,iron);cap(w0-Y*.077,w0+Y*.077,.016,trim);
 for(int k=0;k<72;k++){
 double ang=k*Math.PI/36;V r=Y*Math.Cos(ang)+S*Math.Sin(ang);
 V pt=cen+r*.251;
 cap(cen,pt,.024,b);ball(pt,.024,0xe6ba76);
 V next=cen+(Y*Math.Cos(ang+Math.PI/36)+S*Math.Sin(ang+Math.PI/36))*.251;
 cap(pt,next,.024,0xe6ba76);
 }
 for(int j=-1;j<=1;j+=2){
 cap(cen+n*.013,cen+n*.013+Y*.219*j,.011,trim);
 cap(cen+n*.013,cen+n*.013+S*.219*j,.011,trim);
 for(int k=-1;k<=1;k+=2)cap(cen+n*.014+Y*.168*j,cen+n*.014+S*.105*k,.010,c);
 }
 cap(cen+n*.013-Y*.044,cen+n*.013+Y*.044,.011,high);
 
 
 
 }for(int j=-2;j<=1;j++){V q=g+axis*((j+.5)*.024);cap(q+Z*.037+tangent*.023,q+Z*.037-tangent*.023,.019,joint);}
 cap(g+Z*.036+axis*.04,g+Z*.052+tangent*.027,.022,iron);
 }
 static void text(Graphics g,string s,int x,int y,int k,int col){
 using(Font font=new Font("Segoe UI",k,FontStyle.Bold,GraphicsUnit.Pixel))using(Brush brush=new SolidBrush(Color.FromArgb(col>>16,(col>>8)&255,col&255)))g.DrawString(s,font,brush,x,y);}
 static V[,] history=new V[10,30];static int hist;
 static void effects(Graphics g){
 for(int i=startId;i<stopId;i++){
  if(visible(i)<.85)continue;
  int id=21*i;V p=project(P[id+16]);
  for(int j=9;j>0;j--)history[j,i]=history[j-1,i];history[0,i]=p;
  int count=Math.Min(hist,cam==0?4:9);
  for(int j=1;j<=count;j++){
   V a=history[j-1,i],b=history[j,i];
   double speed=Math.Min(1,Math.Sqrt((a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y))*60/(sc*(cam==0?2:1)*6));
   double k=speed*(1-j/(count+1.0));
   if(k<.08)continue;
   int r=lead(i)?69:255,green=lead(i)?243:164,blue=lead(i)?255:64;
   for(int l=0;l<2;l++)using(Pen pen=new Pen(Color.FromArgb((int)((l==0?56:208)*k),r,green,blue),(float)(1+(l==0?.075:.017)*sc*k))){
    pen.StartCap=pen.EndCap=LineCap.Round;
    g.DrawLine(pen,(float)a.x,(float)a.y,(float)b.x,(float)b.y);
   }
  }
 }
 hist++;
 }
 static string[] changes=File.ReadAllLines("outputs/CombatDirector13/moves.csv");
 static V groundPoint(int i){V p=P[21*i];return project(new V(p.x,0,p.z));}
 static void mark(Graphics g,int i,double radius,Color color){
  V p=groundPoint(i);float rx=(float)(radius*sc),ry=rx*(cam==0?.63f:.57f);
  using(Pen pen=new Pen(color,2.3f))g.DrawEllipse(pen,(float)p.x-rx,(float)p.y-ry,2*rx,2*ry);
 }
 static void overlay(Graphics g){
 if(cam>0){
 int j=cam-1;double gap=t-hits[j]/60.0;
 text(g,titles[j],29,660,23,0xf4faff);
 text(g,gap<-.66?(lead(losers[j])?"ფარით მოგერიება":"ხმლით მოგერიება"):gap<.18?"ფინიშერი":"რეაქცია",570,660,22,0xffcc70);
 text(g,gap<-.5?"1×":"0.5×",1000,660,22,0x70efe0);return;}
 if(n>0 && t>=begin[0]/60.0){
 int done=0;
 for(int j=0;j<n;j++){
 double dt=t-hits[j]/60.0;if(dt>=-.001)done++;
 if(t<begin[j]/60.0||dt>.6)continue;
 V a=groundPoint(wins[j]),b=groundPoint(losers[j]);
 if(dt<0){using(Pen l=new Pen(Color.FromArgb(175,100,243,231),2)){l.DashStyle=DashStyle.Dot;l.EndCap=LineCap.ArrowAnchor;g.DrawLine(l,(float)a.x,(float)a.y,(float)b.x,(float)b.y);}
 mark(g,wins[j],.48,Color.Turquoise);}
 mark(g,losers[j],.56,dt<0?Color.Gold:Color.OrangeRed);
 }
 text(g,done==n?victory():"ფინიშერები     "+done,29,660,22,0xffcc70);
 text(g,done==n?"ბრძოლა დასრულდა":"შემსრულებელი    →    სამიზნე",670,660,20,0xc1d1dd);return;}
 int[] counts={4,1,2,2,3,1,2,4,2};int total=0;int current=0;int next=-1;
 foreach(string row in changes){
  string[] a=row.Split(',');int id=int.Parse(a[0]),before=Array.IndexOf(idx,int.Parse(a[3])),after=Array.IndexOf(idx,int.Parse(a[4]));
  double x=int.Parse(a[1])/30.0,y=int.Parse(a[2])/30.0;
  if(t>=x)counts[before]--;
  if(t>=y){counts[after]++;total++;if(id==1)current=after;}
  if(t<x||t>=y)continue;
  if(id==1)next=after;
  if(cam!=0&&id!=1 && (id!=14||visible(14)<.85))continue;
  V p=groundPoint(id),q=groundPoint(idx[after]);Color col=id==1?Color.FromArgb(238,155,255):Color.FromArgb(255,230,105);
  using(Pen line=new Pen(col,2.1f)){line.DashStyle=DashStyle.Dash;line.EndCap=LineCap.ArrowAnchor;
   g.DrawLine(line,(float)p.x,(float)p.y,(float)q.x,(float)q.y);}
  mark(g,id,.46,col);
 }
 mark(g,1,.44,Color.FromArgb(228,159,255));
 for(int j=0;j<(cam==0?9:2);j++){
  V pt=groundPoint(idx[j]);int x=(int)pt.x,y=(int)pt.y;
  int y0=y+(cam==0?14:40);
  using(Brush bg=new SolidBrush(Color.FromArgb(212,6,17,26)))g.FillRectangle(bg,x-22,y0,45,20);
  text(g,((char)(65+j)).ToString()+"  "+counts[j],x-16,y0-1,15,0x80f8e6);
 }
 int target=next>=0?next:current;
 if(cam!=0)mark(g,idx[target],.49,Color.Aquamarine);
 string state=next>=0?"გადასვლა    "+(char)(65+current)+"  →  "+(char)(65+next):"მეტოქე    "+(char)(65+current);
 text(g,cam==0?"ჯგუფის ცვლილება    "+total:"მონიშნული გნომი     /     "+state,29,663,20,cam==0?0x7bf4df:0xe3b0ff);
 text(g,cam==0?"A–I    /    შემტევების რაოდენობა":"A     →     B     →     A",700,663,19,0xc1d1dd);
 }
 static void draw(Bitmap im){
 Array.Copy(ground,pixels,N);for(int k=0;k<N;k++)depth[k]=-10000;
 for(int j=startId*21;j<stopId*21;j+=21){if(visible(j/21)<.2)continue;shadow(P[j],.8,cam==0?.32:.29,.55);foreach(int k in new int[]{9,12})shadow(P[j+k],.287,cam==0?.122:.098,.83);}
 for(int i=startId;i<stopId;i++)if(visible(i)>=1)participant(i);
 for(int i=startId;i<stopId;i++)if(visible(i)<1)participant(i);
 var bits=im.LockBits(new Rectangle(0,0,W,H),ImageLockMode.WriteOnly,PixelFormat.Format32bppRgb);Marshal.Copy(pixels,0,bits.Scan0,N);im.UnlockBits(bits);
 using(Graphics g=Graphics.FromImage(im)){
 g.SmoothingMode=SmoothingMode.AntiAlias;
 effects(g);
 int white=0xf1f6fc,teal=0x63ecda;
 g.FillRectangle(new SolidBrush(Color.FromArgb(10,20,31)),0,0,W,58);
 text(g,"COMBAT DIRECTOR",28,13,24,white);text(g,"0.13",297,16,18,teal);int[] active=countsAtTime();text(g,"ადამიანი ×"+active[0],395,14,20,0x47cfff);text(g,"ორკი ×"+active[1],594,14,20,0x96db41);text(g,"გნომი ×"+active[2],751,14,20,0xff9c31);
 text(g,cam==0?"დარჩა     "+(active[0]+active[1]+active[2])+"   /   30":"ბოლო დუელი",952,14,21,white);
 overlay(g); text(g,t.ToString("0.00",System.Globalization.CultureInfo.InvariantCulture)+" s",1161,662,21,teal);
 g.FillRectangle(Brushes.SlateGray,29,702,1220,3);g.FillRectangle(Brushes.Turquoise,29,701,(int)(1220*progress),4);
 for(int i=1;i<events.Length;i++){
 string[] row=events[i].Split(',');double dt=t-double.Parse(row[0],System.Globalization.CultureInfo.InvariantCulture);
 if(dt<-.0001||dt>.145)continue;
 int a=(int)double.Parse(row[2],System.Globalization.CultureInfo.InvariantCulture)*21;
 if(a<startId*21||a>=stopId*21||visible(a/21)<.9)continue;
 V q=project(mix(P[a+14],P[a+16],double.Parse(row[4],System.Globalization.CultureInfo.InvariantCulture)!=2||t>24?1:(lead(a/21)?.762:.69)));
 if(dt<.001 || impact[i].x==0)impact[i]=q;else q=impact[i];
 float radius=(float)(sc*(.07+dt*2.45));
 using(Pen glow=new Pen(Color.FromArgb((int)(160*(1-dt/.16)),255,241,186),2))g.DrawEllipse(glow,(float)q.x-radius,(float)q.y-radius,radius*2,radius*2);
 using(Pen pen=new Pen(Color.FromArgb((int)(246*(1-dt/.16)),lead(a/21)?78:255,233,lead(a/21)?255:144),2))
 for(int j=0;j<16;j++){double ang=j*.3927+.09*Math.Sin(17*j);double r=(cam==0?4:10)+dt*sc*(1.3+.63*Math.Sin(45*j));
 double offset=dt*dt*sc*2;
 g.DrawLine(pen,(float)(q.x+Math.Cos(ang)*r),(float)(q.y+offset+Math.Sin(ang)*r),(float)(q.x+Math.Cos(ang)*(r+(cam==0?6:17))),(float)(q.y+offset+Math.Sin(ang)*(r+(cam==0?6:17))));}
 } }} static void Main(string[] args){
 load();cam=int.Parse(args[0]);floor();int start=int.Parse(args[1]),end=int.Parse(args[2]);
 using(var file=new BinaryReader(File.OpenRead("work/duel13/arena.bin")))using(var im=new Bitmap(W,H,PixelFormat.Format32bppRgb))using(var stream=Console.OpenStandardOutput()){
 byte[] raw=new byte[4*N];
 for(int i=start;i<end;i++){
 int frame=frameAt(i);t=frame/60.0;progress=i/(double)end;file.BaseStream.Position=frame*630*12;
 for(int j=0;j<630;j++)P[j]=new V(file.ReadSingle(),file.ReadSingle(),file.ReadSingle());
 draw(im);
 if(args.Length>3)im.Save("work/duel13/v"+cam+"-"+i+".png",ImageFormat.Png);
 else {var bits=im.LockBits(new Rectangle(0,0,W,H),ImageLockMode.ReadOnly,PixelFormat.Format32bppRgb);Marshal.Copy(bits.Scan0,raw,0,raw.Length);im.UnlockBits(bits);stream.Write(raw,0,raw.Length);}
 }}}
}