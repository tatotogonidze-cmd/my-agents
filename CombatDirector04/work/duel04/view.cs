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
 static double sc;static V[] P=new V[57];static double t;static byte[] hud=File.ReadAllBytes("work/duel04/hud.bin");static int cam;
 static int rgb(double r,double g,double b){return (Math.Min(255,(int)r)<<16)+(Math.Min(255,(int)g)<<8)+Math.Min(255,(int)b);}
 static V project(V p){p=p-Y*1.06;return new V(640+sc*p.D(R),348-sc*p.D(U),p.D(F)*sc);}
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
 double theta=cam==0?1.57:1.19,e=cam==0?.175:.436;
 R=new V(Math.Cos(theta),0,-Math.Sin(theta));F=new V(Math.Sin(theta)*Math.Cos(e),Math.Sin(e),Math.Cos(theta)*Math.Cos(e));U=F.C(R);sc=cam==0?214:188;
 double baseY=project(X*0).y;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 double a=(x-640)/sc,b=(y-baseY)/sc/Math.Sin(e),l=Math.Sqrt(a*a+b*b),f=Math.Max(0,1-(l/4)),shade=15+22*f+6.0*y/H;
 double u=a*R.x-b*R.z,v=a*R.z+b*R.x;
 if(Math.Abs(l-2.13)<.016 || Math.Abs(l-2.17)<.005 || Math.Abs(l-1.56)<.004)shade+=26;
 if(Math.Abs(l-.53)<.006 || Math.Abs(u)<.004&&l<2.14)shade+=17;
 if(Math.Abs(u-Math.Round(u))<.004||Math.Abs(v-Math.Round(v))<.004)shade+=4;
 ground[y*W+x]=rgb(shade*.75,shade*1.1+4,shade*1.42+8);
 }}
 static void fighter(int i){
 V[] p=new V[19];Array.Copy(P,19*i,p,0,19);
 int dark=0x172637,joint=0x304358,iron=0x748697,trim=0xe4e4cf,c=i==0?0x12bcae:i==1?0xf05b36:0x8484ff,b=i==0?0x107578:i==1?0xa03928:0x4344ae,high=i==0?0x99ffed:0xffcc74;
 V Z=p[17].C(Y),X=p[17],legZ=p[18].C(Y); V H0=p[0],ch=p[1],head=p[2],up=(ch-H0).U(),f=up.C(Z);
 cap(p[7],p[10],.114,joint);cap(H0,ch,.123,dark);
 band(H0,ch,.29,.4,.139,b);band(H0,ch,.16,.20,.15,dark);ball(H0+f*.14+up*.08,.028,trim);
 cap(ch,head,.079,dark);cap(p[3],p[4],.077,joint);ball(ch,i==0?.147:.16,c);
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
 ball(sh,i==0?.089:.102,b);ball(sh+up*.025,.099,c);
 band(el,w,.25,.68,.072,c);band(el,w,.72,.76,.065,trim);ball(w,.069,dark);
 if(a==1){cap(w+up*.022,w-up*.027,.057,joint);ball(w+f*.033,.041,b);}
 }
 ball(head,.135,joint);ball(head+up*.023,.134,c);
 cap(head+up*.065+f*.046,head+up*.075-f*.056,.087,b);
 cap(head+f*.092+Z*.064,head+f*.092-Z*.064,.055,0x091421);
 cap(head+f*.139+Z*.052+up*.008,head+f*.139-Z*.052+up*.008,.011,high);
 ball(head+f*.078-up*.068,.054,dark);
 for(int j=-1;j<=1;j+=2)ball(head+Z*(.127*j),.035,iron);
 V A=p[15],B=p[16],g=p[14],axis=(B-A).U();
 V tangent=Z.C(axis),h=g+axis*.144;
 cap(A,h,.013,dark);cap(h-tangent*.064,h+tangent*.064,.016,0xecc173);
 cap(h,B,.013,0xefffff);cap(h+Z*.008,B-axis*.058+Z*.008,.005,iron);
 ball(A,.013,high);
 if(i==0){V w0=p[6],n=X,cen=w0+n*.125;
 cap(w0,cen,.018,iron);cap(w0-Y*.077,w0+Y*.077,.016,trim);
 for(int k=0;k<72;k++){
 double ang=k*Math.PI/36;V r=Y*Math.Cos(ang)+Z*Math.Sin(ang);
 V pt=cen+r*.251;
 cap(cen,pt,.024,b);ball(pt,.024,0xe6ba76);
 V next=cen+(Y*Math.Cos(ang+Math.PI/36)+Z*Math.Sin(ang+Math.PI/36))*.251;
 cap(pt,next,.024,0xe6ba76);
 }
 for(int j=-1;j<=1;j+=2){
 cap(cen+n*.013,cen+n*.013+Y*.219*j,.011,trim);
 cap(cen+n*.013,cen+n*.013+Z*.219*j,.011,trim);
 for(int k=-1;k<=1;k+=2)cap(cen+n*.014+Y*.168*j,cen+n*.014+Z*.105*k,.010,c);
 }
 cap(cen+n*.013-Y*.044,cen+n*.013+Y*.044,.011,high);
 
 
 
 }for(int j=-2;j<=1;j++){V q=g+axis*((j+.5)*.024);cap(q+Z*.037+tangent*.023,q+Z*.037-tangent*.023,.019,joint);}
 cap(g+Z*.036+axis*.04,g+Z*.052+tangent*.027,.022,iron);
 }
 static void text(Graphics g,string s,int x,int y,int k,int col){
 using(Font font=new Font("Segoe UI",k,FontStyle.Bold,GraphicsUnit.Pixel))using(Brush brush=new SolidBrush(Color.FromArgb(col>>16,(col>>8)&255,col&255)))g.DrawString(s,font,brush,x,y);}
 static void draw(Bitmap im){
 Array.Copy(ground,pixels,N);for(int k=0;k<N;k++)depth[k]=-10000;
 for(int j=0;j<57;j+=19){shadow(P[j],.8,cam==0?.118:.29,.55);foreach(int k in new int[]{9,12})shadow(P[j+k],.287,cam==0?.053:.098,.83);}
 fighter(0);fighter(1);fighter(2);
 var bits=im.LockBits(new Rectangle(0,0,W,H),ImageLockMode.WriteOnly,PixelFormat.Format32bppRgb);Marshal.Copy(pixels,0,bits.Scan0,N);im.UnlockBits(bits);
 using(Graphics g=Graphics.FromImage(im)){
 g.SmoothingMode=SmoothingMode.AntiAlias;
 int white=0xf1f6fc,teal=0x63ecda,grey=0x9db5c8;
 g.FillRectangle(new SolidBrush(Color.FromArgb(10,20,31)),0,0,W,68);
 text(g,"COMBAT DIRECTOR",30,16,25,white);text(g,"0.4    /    2 vs 1",294,20,19,teal);
 text(g,cam==0?"01    /    1×     ჩვეულებრივი":"02    /    0.5×     შენელებული",927,19,21,white);
 string phase=t<1.4?"01    /    მარჯვენა ფლანგი":t<1.93?"ფარის რეაქცია":t<3.4?"02    /    მიბრუნება":t<3.98?"ფარის რეაქცია":t<5.4?"03    /    განმეორებითი შეტევა":"წონასწორობის აღდგენა";
 text(g,phase,32,642,24,white);
 int index=(int)Math.Round(t*60)*8;
 double sx=BitConverter.ToSingle(hud,index),bx=BitConverter.ToSingle(hud,index+4);
 text(g,"ფარი   "+Math.Round(sx)+" მმ",510,644,20,teal);
 text(g,"მკერდი   "+Math.Round(bx)+" მმ",764,644,20,white);
 text(g,t.ToString("0.00",System.Globalization.CultureInfo.InvariantCulture)+" s",1158,644,22,grey);
 g.FillRectangle(Brushes.SlateGray,36,690,1208,3);g.FillRectangle(new SolidBrush(Color.FromArgb(90,225,205)),36,689,(int)(1208*t/7),5);
 foreach(double v in new double[]{1.4,3.4,5.4}){int x=(int)(36+1208*v/7);g.FillEllipse(v==3.4?Brushes.Aquamarine:Brushes.Coral,x-6,685,12,12);}
 double dt=t<3?t-1.4:t<5?t-3.4:t-5.4;
 if(dt>=0&&dt<.19){
 V q=P[t>=3&&t<5?54:35]-P[17]*.013;V scn=project(q);
 using(Pen pen=new Pen(Color.FromArgb((int)(235*(1-dt/.19)),255,225,128),3))
 for(int j=0;j<9;j++){double ang=j*6.283/9;double r=10+dt*191;g.DrawLine(pen,(float)(scn.x+Math.Cos(ang)*r),(float)(scn.y+Math.Sin(ang)*r),(float)(scn.x+Math.Cos(ang)*(r+9)),(float)(scn.y+Math.Sin(ang)*(r+9)));}
 }
 }}
 static void Main(string[] args){
 cam=int.Parse(args[0]);floor();int start=int.Parse(args[1]),end=int.Parse(args[2]);
 using(var file=new BinaryReader(File.OpenRead("work/duel04/poses.bin")))using(var im=new Bitmap(W,H,PixelFormat.Format32bppRgb))using(var stream=Console.OpenStandardOutput()){
 byte[] raw=new byte[4*N];
 for(int i=start;i<end;i++){
 int frame=i*(cam==0?2:1);t=frame/60.0;file.BaseStream.Position=frame*57*12;
 for(int j=0;j<57;j++)P[j]=new V(file.ReadSingle(),file.ReadSingle(),file.ReadSingle());
 draw(im);
 if(args.Length>3)im.Save("work/duel04/v"+cam+"-"+i+".png",ImageFormat.Png);
 else {var bits=im.LockBits(new Rectangle(0,0,W,H),ImageLockMode.ReadOnly,PixelFormat.Format32bppRgb);Marshal.Copy(bits.Scan0,raw,0,raw.Length);im.UnlockBits(bits);stream.Write(raw,0,raw.Length);}
 }}}
}