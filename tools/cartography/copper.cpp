// Tianmu • South Coast survey office. Offline relief and line engraving.
// All positions are in reference-chart coordinates, independent of camera zoom.
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
#include <cstdio>

namespace {
using std::vector;
using std::sqrt;
using std::abs;
using std::cos;
using std::sin;
using std::max;
using std::min;
using std::floor;
using std::ceil;
using std::pow;
using std::exp;
using std::round;
using Field = vector<float>;

struct Vec {
    float x, y;
    Vec operator+(Vec v) const {return {x+v.x,y+v.y};}
    Vec operator-(Vec v) const {return {x-v.x,y-v.y};}
    Vec operator*(float a) const {return {x*a,y*a};}
    float sq() const {return x*x+y*y;}
    float dot(Vec v) const {return x*v.x+y*v.y;}
    Vec normal() const {return {-y,x};}
    Vec unit() const {float len=sqrt(sq());return len>1.e-5f?*this*(1.f/len):Vec{1.f,0.f};}
};

struct Ink {
    float r,g,b;
    Ink operator+(Ink k) const {return {r+k.r,g+k.g,b+k.b};}
    Ink operator-(Ink k) const {return {r-k.r,g-k.g,b-k.b};}
    Ink operator*(float s) const {return {r*s,g*s,b*s};}
    Ink mul(Ink k) const {return {r*k.r,g*k.g,b*k.b};}
};

struct Segment {Vec a,b; float width, height;};
struct Arm {float x,y,w,u,v,r;};

template<class T> T blend(T a,T b,float w){return a+(b-a)*w;}
float sat(float u){return min(max(u,0.f),1.f);}
float smooth(float t){t=sat(t);return t*t*(3.f-2.f*t);}
float ramp(float lo,float hi,float u){return smooth((u-lo)/(hi-lo));}
float sqr(float a){return a*a;}
float cube(float a){return a*a*a;}
float peak(float a){return 1.f-abs(a);}
uint32_t mixbits(uint32_t x){
    x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16;
    return x;
}
float value(int x,int y){
    return float(int32_t(mixbits((uint32_t(x)*0x8da6b343u)^(uint32_t(y)*0xd8163841u))))*4.656612873e-10f;
}
float noise(float x,float y){
    int i=int(floor(x)),j=int(floor(y));
    float f=smooth(x-float(i)),g=smooth(y-float(j));
    return blend(blend(value(i,j),value(i+1,j),f),blend(value(i,j+1),value(i+1,j+1),f),g);
}
float noise(Vec v){return noise(v.x,v.y);}
float harmonic(Vec v,float wave,float k=0.f){
    return noise({(v.x*.7986f-v.y*.6018f)/wave-313.251f+k,(v.x*.6018f+v.y*.7986f)/wave+91.717f-k*.111f});
}
float warp(Vec v,float scale,float k){
    return harmonic(v,scale,k)*.75f+noise(v*(2.18f/scale)+Vec{k,k*.28f})*.38f+harmonic(v,scale*.181f,k+243.f)*.19f;
}
struct Stream {
    uint32_t state;
    float random(){
        state^=state<<13;state^=state>>17;state^=state<<5;
        return float(state>>8)*5.9604645e-8f;
    }
};
struct Relief {
    int nx=0,ny=0,spacing=4;
    Field coast, course, base, runoff, light;
    void reset(int w,int h,int rate){
        nx=w;ny=h;spacing=rate;
        coast.assign(w*h,1.e13f);
        course.assign(w*h,24.f);
        base.assign(w*h,0.f);
        runoff.assign(w*h,0.f);
        light.assign(w*h,0.f);
    }
    float sample(const Field &row,float x,float y) const{
        x=std::clamp(x,0.f,nx-1.001f);y=std::clamp(y,0.f,ny-1.001f);
        int i=int(x),j=int(y);
        int a=i+j*nx;
        float dx=x-i,dy=y-j;
        return blend(blend(row[a],row[a+1],dx),blend(row[a+nx],row[a+nx+1],dx),dy);
    }
    float sample(const Field &row,Vec p) const{return sample(row,p.x*spacing,p.y*spacing);}
    Vec normal(Vec q,float d) const{
        float step=.5f/max(d,.001f);
        return {(sample(base,{q.x+d,q.y})-sample(base,{q.x-d,q.y}))*step,
                (sample(base,{q.x,q.y+d})-sample(base,{q.x,q.y-d}))*step};
    }

    // Squared Euclidean distance by constructing the lower envelope of a
    // line of upward parabolas. Retain sub-pixel positions at the waterline.
    void edt(Field &field) {
        int m=max(nx,ny);
        vector<int> q(m);
        Field f(m),z(m+1);
        for(int pass=0;pass<2;pass++){
            int count=pass?nx:ny, length=pass?ny:nx, dx=pass?nx:1, dy=pass?1:nx;
            for(int r=0;r<count;r++){
                int t=-1;
                for(int i=0;i<length;i++){
                    f[i]=field[r*dy+i*dx];
                    if(f[i]>1.e11f)continue;
                    float s=-1.e11f;
                    while(t>=0){
                        int a=q[t];
                        s=((f[i]-f[a])/(i-a)+float(i+a))*.5f;
                        if(s>z[t])break;
                        --t;
                    }
                    ++t;
                    z[t]=t?s:-1.e11f;
                    q[t]=i;
                }
                if(t<0)continue;
                int j=0;
                for(int i=0;i<length;i++){
                    while(j<t && z[j+1]<i)j++;
                    field[r*dy+i*dx]=f[q[j]]+sqr(i-q[j]);
                }
            }
        }
    }
    void shore(const uint8_t *land) {
        for(int y=1;y+1<ny;y++)for(int x=1;x+1<nx;x++){
            int i=x+y*nx;
            if(land[i]!=land[i+1] || land[i]!=land[i-1] || land[i]!=land[i+nx] || land[i]!=land[i-nx])coast[i]=0.f;
        }
        edt(coast);
        for(int i=0;i<nx*ny;i++)coast[i]=(sqrt(coast[i])+.5f)*(land[i]?1.f:-1.f)/spacing;
    }
    // Linear profiles are registered to the fairways used by the player.
    void streams(const Arm *s,int count) {
        Field keel(nx*ny,1.e13f);
        for(int i=0;i<count;i++){
            auto c=s[i];
            int index=int(round(c.x*spacing))+int(round(c.y*spacing))*nx;
            keel[index]=0;
        }
        edt(keel);
        for(int i=0;i<nx*ny;i++)course[i]=sqrt(keel[i])/spacing;
        for(int i=0;i<count;i++){
            auto c=s[i];
            Vec a={c.x,c.y};
            Vec b={c.u,c.v};
            Vec d=b-a;
            float k=1.f/max(d.sq(),1.e-9f);
            float border=max(c.w,c.r)+2.8f;
            int x0=max(0,int((min(a.x,b.x)-border)*spacing));
            int y0=max(0,int((min(a.y,b.y)-border)*spacing));
            int x1=min(nx,int((max(a.x,b.x)+border)*spacing)+1);
            int y1=min(ny,int((max(a.y,b.y)+border)*spacing)+1);
            for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){
                Vec v={float(x)/spacing-a.x,float(y)/spacing-a.y};
                float t=sat(v.dot(d)*k);
                int j=x+y*nx;
                course[j]=min(course[j],sqrt((v-d*t).sq())-blend(c.w,c.r,t));
            }
        }
    }
    void fold(const Segment *front,int count,const Vec *town,int ntown) {
        Field ridges(nx*ny),clear(nx*ny,1.f);
        float du=1.f/spacing;
        for(int i=0;i<count;i++){
            Segment seg=front[i];
            Vec a=seg.a,b=seg.b,d=b-a;
            float radius=seg.width,h=seg.height,k=1.f/max(d.sq(),1.e-9f);
            int x0=max(0,int((min(a.x,b.x)-radius)*spacing));
            int y0=max(0,int((min(a.y,b.y)-radius)*spacing));
            int x1=min(nx,int((max(a.x,b.x)+radius)*spacing)+1);
            int y1=min(ny,int((max(a.y,b.y)+radius)*spacing)+1);
            for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){
                Vec v=Vec{du*x,du*y}-a;
                float t=sat(v.dot(d)*k);
                int j=x+y*nx;
                float q=sqrt((v-d*t).sq())/radius;
                float uplift=h*(1.f-.84f*q)*(1.f-smooth(q));
                ridges[j]=max(ridges[j],uplift);
            }
        }
        for(int i=0;i<ntown;i++){
            Vec a=town[i];
            float r=13.5f;
            for(int y=int((a.y-r)*spacing);y<int((a.y+r)*spacing)+1;y++)
                for(int x=int((a.x-r)*spacing);x<int((a.x+r)*spacing)+1;x++){
                    float d=sqrt((Vec{x*du,y*du}-a).sq());
                    clear[x+y*nx]=.08f+.92f*ramp(2.8f,r,d);
                }
        }
        for(int y=0;y<ny;y++)for(int x=0;x<nx;x++){
            int i=x+y*nx;
            float shore=coast[i];
            if(shore<-.35f)continue;
            Vec q={du*x,du*y};
            Vec p=q+Vec{warp(q,17.43f,12.f),warp(q,18.73f,381.f)}*5.4f;
            Vec f=q+Vec{warp(q,5.16f,-739.f),warp(q,5.75f,94.f)}*1.85f;
            p=p+(f-q)*.53f;
            float band=sample(ridges,p);
            float low=warp(p,27.4f,23.15f)*.53f;
            float seep=course[i];
            float arch=.72f+.52f*harmonic(p,15.33f,88.f)+.32f*noise(f*.123f);
            float plain=.32f+max(low,.0f)*1.9f+max(.0f,arch-.38f)*.53f+min(shore,48.f)*.016f;
            float peakfield=0.f;
            if(band>.005f || arch>.80f){
                float strath=sqr(peak(harmonic(p,13.65f,3.41f)));
                float fold=sqr(peak(noise(Vec{p.y,p.x}*.148f+Vec{118.3f,66.1f})));
                float spur=sqr(peak(harmonic(f,2.9f,57.3f)));
                float rib=sqr(peak(noise(f*.723f)));
                float scree=peak(harmonic(q,.62f,21.f));
                peakfield=(.22f+strath*.46f+.33f*fold+.2f*spur+.091f*rib+.044f*scree);
            }
            float hills=sqr(max(arch-.78f,0.f))*5.f;
            float foothill=(band+hills)*peakfield;
            foothill*=.35f+.65f*sat(arch+.47f);
            float carved=ramp(-.32f,3.68f+.24f*foothill,seep);
            float shelf=ramp(-.3f,4.f+2.f*(1.f-sat(arch)),shore);
            float terrace=clear[i]*(.64f+.36f*ramp(.01f,12.f,seep));
            float fine=noise(q*.38f)*.084f+harmonic(q,1.16f,39.f)*.05f+noise(q*1.52f)*.023f;
            float flume=(.23f+.77f*ramp(-.42f,6.2f,seep))*(.68f+.32f*terrace);
            base[i]=max(0.f,(plain*flume+.26f*low+fine+foothill*carved*terrace)*(.23f+.77f*sqrt(shelf))*
                             ramp(-.3f,.78f,shore)*ramp(-1.4f,-.16f,seep));
        }
    }

    struct Bed{float elevation,dx,dy;};
    Bed gradient(float x,float y)const{
        int i=int(x),j=int(y);
        int a=i+j*nx;
        float dx=x-i,dy=y-j;
        float b=base[a],c=base[a+1],d=base[a+nx],e=base[a+nx+1];
        return {blend(blend(b,c,dx),blend(d,e,dx),dy),blend(c-b,e-d,dy),blend(d-b,e-c,dx)};
    }
    void wear(float x,float y,float z){
        int i=int(x),j=int(y),a=i+j*nx;
        float dx=x-i,dy=y-j;
        base[a]+=z*(1.f-dx)*(1.f-dy);
        base[a+1]+=z*dx*(1.f-dy);
        base[a+nx]+=z*dy*(1.f-dx);
        base[a+nx+1]+=z*dx*dy;
    }

    // Progressive hydraulic weathering removes material on steep ground and
    // carries it to a break of slope. Stream density is kept for the second ink.
    void weather(float amount){
        Stream rng{0x96faa35cu};
        int count=int(nx*ny*amount);
        for(int n=0;n<count;n++){
            float x=2.f+rng.random()*(nx-5.f),y=2.f+rng.random()*(ny-5.f);
            int a=int(y)*nx+int(x);
            if(base[a]<.37f || coast[a]<.43f)continue;
            float dx=0,dy=0,silt=0.f,speed=.82f,load=.83f;
            for(int j=0;j<48;j++){
                a=int(y)*nx+int(x);
                if(course[a]<.18f || coast[a]<.06f)break;
                Bed h=gradient(x,y);
                dx=dx*.16f-h.dx*.91f;
                dy=dy*.16f-h.dy*.91f;
                float mag=sqrt(dx*dx+dy*dy);
                if(mag<1.e-4f)break;
                dx/=mag;dy/=mag;
                float u=x+dx,v=y+dy;
                if(u<2 || v<2 || u>nx-3 || v>ny-3)break;
                float change=gradient(u,v).elevation-h.elevation;
                float capacity=max(-change,.005f)*speed*load*3.2f;
                if(silt>capacity || change>0.f){
                    float deposit=change>0.f?min(change,silt):.29f*(silt-capacity);
                    silt-=deposit;
                    wear(x,y,deposit);
                }else{
                    float cut=min(-change*.92f,.24f*(capacity-silt));
                    if(cut<0.f)break;
                    wear(x,y,-.34f*cut);
                    wear(x-.76f,y,-.165f*cut);
                    wear(x+.76f,y,-.165f*cut);
                    wear(x,y-.76f,-.165f*cut);
                    wear(x,y+.76f,-.165f*cut);
                    silt+=cut;
                }
                speed=sqrt(max(.012f,speed*speed-change*2.f));
                runoff[a]+=load;
                load*=.949f;
                x=u;y=v;
            }
        }
        for(int j=0;j<2;j++){
            Field f=base;
            for(int y=1;y<ny-1;y++)for(int x=1;x<nx-1;x++){
                int i=y*nx+x;
                float avg=(base[i+1]+base[i-1]+base[i+nx]+base[i-nx])*.25f;
                float lo=min(min(base[i+1],base[i-1]),min(base[i+nx],base[i-nx]));
                float mask=ramp(.38f,.93f,base[i]-lo);
                f[i]=blend(base[i],avg,.19f+.31f*mask);
            }
            base.swap(f);
        }
    }

    // Combine penumbra from the north-west and soft sky occlusion. This is
    // also the density field for the hachure pen.
    void sun(){
        for(int y=26;y<ny-26;y++)for(int x=26;x<nx-26;x++){
            int i=y*nx+x;
            if(coast[i]<-1.f)continue;
            float top=base[i];
            float ambient=0.f,shade=0.f;
            for(int step:{1,3,7,14,25}){
                int row=step*nx;
                float high=base[i-step]+base[i+step]+base[i-row]+base[i+row];
                float factor=spacing/float(step);
                ambient+=std::clamp((high*.25f-top)*factor,-.6f,.6f);
                float diagonal=max(base[i-row-step],base[i-row-int(.54f*step)]);
                shade=max(shade,(diagonal-top)*factor);
            }
            float left=base[i-1]+.69f*base[i-3]+.36f*base[i-8];
            float right=base[i+1]+.69f*base[i+3]+.36f*base[i+8];
            float up=base[i-nx]+.69f*base[i-3*nx]+.36f*base[i-8*nx];
            float down=base[i+nx]+.69f*base[i+3*nx]+.36f*base[i+8*nx];
            float dx=(right-left)*spacing*.099f,dy=(down-up)*spacing*.099f;
            float diffuse=(dx*.603f+dy*.57f+.56f)/sqrt(1.f+dx*dx+dy*dy);
            float value=.58f+(diffuse-.56f)*.877f - ambient*.127f - .255f*ramp(.89f,2.46f,shade);
            light[i]=std::clamp(value,-.41f,1.27f);
        }
    }
    void cache(const char *name,bool write){
        auto file=std::fopen(name,write?"wb":"rb");
        if(!file)return;
        for(Field *f:{&coast,&course,&base,&runoff,&light}){
            if(write)std::fwrite(f->data(),sizeof(float),f->size(),file);
            else std::fread(f->data(),sizeof(float),f->size(),file);
        }
        std::fclose(file);
    }
};
Relief terrain;
} // namespace

extern "C" void cut(const uint8_t *land,int nx,int ny,int scale,const Arm *r,int nr,
                     const Segment *ridge,int count,const Vec *cities,int ncity,
                     const char *file,float passes){
    terrain.reset(nx,ny,scale);
    if(!land){terrain.cache(file,false);return;}
    terrain.shore(land);
    terrain.streams(r,nr);
    terrain.fold(ridge,count,cities,ncity);
    terrain.weather(passes);
    terrain.sun();
    terrain.cache(file,true);
}

// printing inks
namespace {
uint8_t byte(float x){return uint8_t(std::clamp(x+.5f,0.f,255.f));}
void paint(uint8_t *p, Ink ink){
    p[0]=byte(ink.r);p[1]=byte(ink.g);p[2]=byte(ink.b);
}
float stroke(float d,float half,float aa){
    return 1-ramp(half-aa,half+aa,abs(d));
}

struct Print {
    int w,h;
    Vec origin;
    float factor;
    uint8_t *pixels;     // red, green, blue
    uint8_t *features;   // forest, wet ground, vegetation zone, arable

    void hatch(Vec a, Vec b, Ink color, float intensity, float size){
        Vec v=b-a;
        float end=max(1.e-6f,v.sq());
        int i0=max(0,int(min(a.x,b.x))-2), j0=max(0,int(min(a.y,b.y))-2);
        int i1=min(w-1,int(max(a.x,b.x))+2), j1=min(h-1,int(max(a.y,b.y))+2);
        for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){
            Vec delta=Vec{float(i),float(j)}-a;
            float t=sat(v.dot(delta)/end);
            float distance=sqrt((delta-v*t).sq());
            float k=sat(size+.61f-distance)*intensity;
            if(k<1.e-3f)continue;
            uint8_t* ptr=pixels+(j*w+i)*3;
            paint(ptr,blend(Ink{float(ptr[0]),float(ptr[1]),float(ptr[2])},color,k));
        }
    }
    void burr(){
        // Like the successive touches of a rocking burin: each taper is
        // tangent to the fall line. A second, darker series faces the shade.
        Stream seed{0x35871639u};
        for(int pass=0;pass<2;pass++){
            int count=int(w*h/(factor*factor)*(pass?3.65f:4.85f));
            for(int v=0;v<count;v++){
                Vec p={seed.random()*w,seed.random()*h};
                Vec q=origin+p*(1.f/factor);
                float h0=terrain.sample(terrain.base,q);
                if(h0<1.f || terrain.sample(terrain.coast,q)<.38f || terrain.sample(terrain.course,q)<.21f)continue;
                Vec gradient=terrain.normal(q,.53f);
                float grade=sqrt(gradient.sq());
                float aspect=terrain.sample(terrain.light,q);
                float hard=ramp(.084f,.75f,grade);
                if(seed.random()>hard)continue;
                float breadth=seed.random()*.032f+.027f;
                float len=(.27f+.79f*seed.random())*ramp(.0f,.59f,grade);
                bool white=!pass && (aspect>.74f && seed.random()>.43f);
                float spread=.5f*(seed.random()-.5f);
                Ink color=white?Ink{255,251,222}:Ink{46,38,31};
                float dark=ramp(.79f,.14f,aspect);
                float intensity=white?.51f:(.47f+.26f*dark);
                if(pass){
                    if(seed.random()>dark)continue;
                    color={49,44,38};
                    intensity=.38f+.34f*dark;spread-=.87f;len*=.84f;
                }
                intensity*=min(1.f,factor*.18f)*(.46f+.54f*seed.random());
                int steps=max(2,int(ceil(len*3.5f)));
                Vec next=p;
                Vec slope=(gradient+gradient.normal()*spread).unit();
                for(int i=0;i<steps;i++){
                    if(i){
                        Vec g=terrain.normal(origin+p*(1.f/factor),.4f);
                        if(slope.dot(g)<-.11f)break;
                        slope=blend(slope,(g+g.normal()*spread).unit(),.49f).unit();
                    }
                    next=p-slope*(len*factor/steps);
                    float width=breadth*(.64f+.58f*sin((i+.5f)/steps*3.14159f))*factor;
                    hatch(p,next,color,intensity,width);
                    p=next;
                }
            }
        }
    }

    Ink marine(Vec q,float d,float aa,float grain,float wide){
        float mottle=harmonic(q,11.2f,99.f)*.65f+grain*.35f;
        float width=warp(q,31.f,64.f)*.49f+harmonic(q,4.f,131.f)*.07f;
        float v=d*std::clamp(1.f+width,.47f,1.51f);
        Ink foam={216,210,173};
        Ink shallows={122,160,151};
        Ink bay={64,116,122};
        Ink sound={37,76,89};
        Ink deep={26,51,66};
        Ink ink=blend(foam,shallows,ramp(-1.21f,5.84f,v));
        ink=blend(ink,bay,ramp(1.78f,17.5f,v));
        ink=blend(ink,sound,ramp(9.f,47.f,v));
        ink=blend(ink,deep,ramp(33.f,122.f,v));
        ink=ink+Ink{7,7,6}*(mottle+wide*.57f);
        // Tidal soundings: dark scales, a warm light edge and a fine white
        // thread cut through the sea-green tints. Their spacing increases.
        float shelf=d+.062f*harmonic(q,.55f,13.f);
        shelf+=warp(q,3.73f,316.22f)*.32f*ramp(1.f,12.5f,d);
        float step=std::log1p(shelf*.204f)*5.94f;
        float ds=(1.f+.204f*shelf)/1.212f;
        float dark=stroke((step-round(step))*ds,.12f+.003f*shelf,aa);
        float pale=stroke((step-round(step)-.222f)*ds,.12f+.003f*shelf,aa);
        float tint=(.44f-.24f*ramp(8.f,33.f,d))*(1.f-ramp(7.f,36.f,d));
        float whorl=warp(q,1.36f,211.f)*.21f;
        ink=blend(ink,Ink{35,63,77},dark*tint*(1.f+whorl));
        ink=blend(ink,Ink{242,233,199},pale*tint*(1.f-whorl));
        float waves=q.y*2.31f+noise(q.x*.12f,q.y*.18f)*.31f+noise(q.x*.37f,q.y*.26f)*.11f;
        float flash=sqr(sqr(sqr(max(0.f,cos(waves*6.283185f)))));
        float source=sat(.55f+noise(q.x*.34f,q.y*1.8f));
        ink=blend(ink,Ink{237,220,186},flash*source*(.22f+.073f*grain)*ramp(1.1f,6.f,d));
        // The coastal key belongs to the water plate. At the estuaries the
        // river key and water colour will take precedence.
        ink=blend(ink,Ink{250,236,199},stroke(d-.405f,.18f,aa)*.71f);
        ink=blend(ink,Ink{40,42,40},(.76f+.17f*grain)*stroke(d,.18f,aa));
        return ink;
    }
    Ink land(Vec q,float shore,float cut,float aa,float grain,float wide,uint8_t *marks){
        float y=terrain.sample(terrain.base,q);
        float sun=terrain.sample(terrain.light,q);
        float scour=terrain.sample(terrain.runoff,q);
        float grade=sqrt(terrain.normal(q,.34f).sq());
        float dry=warp(q,17.3f,183.f)*.47f+.32f+wide*.23f;
        float moist=.61f+.76f*warp(q,8.4f,997.f)+harmonic(q,2.2f,66.f)*.261f;
        Vec bog={(q.x-542.f)/28.f,(q.y-375.f)/22.f};
        float fen=sat(1.28f-bog.sq()*.71f+moist*.28f);
        float swamp=fen*ramp(1.9f,.63f,y)*ramp(.57f,.05f,grade);
        float rockfield=ramp(2.9f,9.7f,y)+ramp(.19f,1.51f,grade)*.75f;
        float high=sat(rockfield);
        float flood=(1.f-ramp(.5f,16.3f,cut*(1.1f+grain*.31f)))*(1.f-ramp(1.5f,3.2f,y));
        float frost=ramp(8.5f,15.4f,y+grain*.87f+moist+max(0.f,scour-9.f)*.021f+wide*1.68f);
        frost*=.53f+.47f*ramp(2.f,.32f,grade);
        float rusty=1.f-ramp(25.f,85.f,sqrt(sqr(q.x-723.f)+sqr(q.y-456.f)));
        // A wet western upland, drier iron country and low heath in
        // the far north keep the landcover distinct between drainage basins.
        float northern=ramp(198.f,72.f,q.y+wide*19.f);
        float range=harmonic(q,88.f,-241.f);
        float lee=ramp(690.f,1010.f,q.x+90.f*range)*ramp(202.f,493.f,q.y);
        float woods=(.185f+moist*.74f+range*.086f-.36f*northern-.241f*lee-.14f*rusty+.48f*ramp(.86f,2.55f,y)-.38f*dry-.27f*flood-.38f*swamp);
        woods=ramp(.41f,1.06f,woods)*ramp(9.4f,4.75f,y)*ramp(1.59f,.25f,grade)*ramp(-.4f,.75f,shore);
        float crop=ramp(2.67f,.74f,y)*ramp(.36f,.085f,grade)*ramp(.4f,1.76f,shore)*ramp(-.11f,.45f,cut)*(1.f-swamp);
        float soft=ramp(.91f,.13f,grade);
        marks[0]=byte(255.f*woods*ramp(.06f,.83f,cut));
        marks[1]=byte(255.f*swamp*ramp(.08f,.52f,cut));
        marks[2]=byte(255.f*ramp(1.5f,7.f,y));
        marks[3]=byte(255.f*crop);
        // Mineral watercolours, kept deliberately transparent over the
        // warm ground of the paper. Vegetation is blue on the back slopes.
        Ink plain=blend(Ink{157,174,130},Ink{216,185,122},sat(dry+.29f));
        plain=blend(plain,Ink{194,137,96},rusty*.81f);
        plain=blend(plain,Ink{207,157,112},lee*.53f);
        plain=blend(plain,Ink{193,187,161},northern*.71f);
        plain=blend(plain,Ink{157,166,118},flood*.42f);
        plain=blend(plain,Ink{114,154,146},swamp*.78f);
        plain=blend(plain,Ink{222,201,151},ramp(5.1f,.45f,shore)*.71f);
        Ink brush=blend(Ink{105,134,96},Ink{53,90,79},sat(.26f+(y-1.6f)*.12f+.27f*moist));
        plain=blend(plain,brush,woods*.79f);
        Ink chalk=blend(Ink{166,142,108},Ink{149,128,113},sat(moist*.72f));
        chalk=blend(chalk,Ink{188,123,88},rusty*.68f);
        Ink rock=blend(chalk,Ink{169,161,148},ramp(5.f,11.f,y));
        Ink milk=blend(rock,Ink{248,242,219},frost);
        Ink ink=blend(plain,milk,high);
        float light=sat((sun-.586f)*1.94f);
        float dark=sat((.586f-sun)*1.22f);
        ink=blend(ink,Ink{252,242,202},light*(.49f+.37f*high)*(1.f-.29f*woods));
        ink=blend(ink,blend(Ink{56,57,53},Ink{36,50,58},high),dark*.81f);
        ink=ink+Ink{15,15,14}*(grain*.71f+wide*.3f);
        // A second, thinner contour every 120 feet. Engraved only where the
        // cut can be distinguished from its neighbours.
        float spacing=.76f;
        float profile=y+grain*.011f;
        float isoline=(profile-round(profile/spacing)*spacing)/max(grade,.001f);
        float contour=stroke(isoline,.043f,aa)*ramp(.057f,.17f,grade)*ramp(1.93f,.77f,grade);
        ink=blend(ink,Ink{77,54,36},contour*.41f);
        ink=blend(ink,Ink{220,218,179},(.25f*ramp(29.f,114.f,scour)*soft));
        if(shore<1.7f){
            ink=blend(ink,Ink{166,107,58},stroke(shore-.44f,.16f,aa)*.5f);
            ink=blend(ink,Ink{39,38,29},stroke(shore,.18f,aa)*.88f);
        }
        return ink;
    }
    void lay(){
        float aa=.7f/factor,step=1.f/factor;
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            Vec q=origin+Vec{x+.5f,y+.5f}*step;
            int cursor=x+y*w;
            float grain=harmonic(q,.42f,77.f)*.71f+harmonic(q,1.45f,125.f)*.39f+noise(q*8.18f)*.46f;
            float wide=harmonic(q,18.f,774.f)+harmonic(q,28.f,331.f)*.58f;
            float coast=terrain.sample(terrain.coast,q);
            float river=terrain.sample(terrain.course,q);
            if(abs(coast)<3.5f){
                float erosion=warp(q,.82f,731.f)*.27f+grain*.035f+harmonic(q,3.4f,317.f)*.211f;
                coast+=erosion*ramp(3.3f,1.2f,abs(coast));
            }
            if(abs(river)<1.6f)river+=(grain*.034f+harmonic(q,.62f,981.f)*.061f)*ramp(1.f,.31f,abs(river));
            Ink ink=coast>0.f?land(q,coast,river,aa,grain,wide,features+cursor*4):
                                 marine(q,-coast,aa,grain,wide);
            if(coast>-.78f && river<1.25f){
                float t=ramp(-.78f,.035f,coast);
                float key=max(.151f,.46f/factor);
                float ribbon=stroke(river-.237f,.17f,aa)*.69f;
                ink=blend(ink,Ink{242,226,181},ribbon*t);
                ink=blend(ink,Ink{42,56,56},stroke(river-.032f,key,aa)*.94f*t);
                Ink blue=blend(Ink{50,83,95},Ink{96,147,147},.43f+.22f*grain);
                blue=blend(blue,Ink{164,186,162},stroke(river+.231f,.099f,aa)*.74f);
                blue=blend(blue,Ink{222,225,197},ramp(.34f,.96f,noise(q.x*.46f,q.y*2.21f))*.52f);
                ink=blend(ink,blue,ramp(.065f,-.17f,river)*ramp(-.78f,-.19f,coast));
            }
            paint(pixels+cursor*3,ink);
        }
    }
};
} // namespace
extern "C" void print_sheet(int w,int h,float x,float y,float ratio,uint8_t *color,uint8_t *marks){
    Print p{w,h,{x,y},ratio,color,marks};
    p.lay();
    p.burr();
}
