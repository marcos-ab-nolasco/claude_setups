// ===================== céu, cidade e água: o chão do show de drones =====================
// Tudo é calculado no shader: nenhuma foto. linha = altura do horizonte em px.
const CEU = G.prog(G.FV, G.HASH + `in vec2 xy; out vec4 o; uniform float wl, T, lz, dr, cid; uniform vec3 c0, c1, dcor; uniform vec2 dc; const float UN=${fl(UN)};
float ns(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y); }
// uma fileira de prédios: larg = largura média, alt = altura máxima, d = distância (mais longe = mais névoa)
vec4 fila(float larg, float alt, float d, float s){ float x=(xy.x-${fl(MX)})/UN+s*97.+4000., q=x/larg, id=floor(q), r=h11(id*3.1+s*17.), w=mix(.62,.96,h11(id*7.7+s*5.)), f=fract(q); if(f>w) return vec4(0.);
  float c=1.-.72*smoothstep(.15,1.,abs(xy.x-${fl(MX)})/${fl(MX)}*mix(.9,.5,d)), h=alt*UN*(.16+.84*pow(r,2.6))*mix(.75,1.,c), y=wl-xy.y; if(y<0.||y>h) return vec4(0.);
  float col=floor(mix(7.,15.,h11(id+s))*larg/46.), lin=mix(4.4,6.2,h11(id*2.+s))*UN; vec2 g=vec2(f/w*col,(h-y)/lin), gi=floor(g), gf=fract(g); float on=step(mix(.82,.58,r),h21(gi+id*13.+s*71.)), jan=step(.22,gf.x)*step(gf.x,.80)*step(.30,gf.y)*step(gf.y,.74), liga=smoothstep(0.,.18,cid*1.5-h11(id*5.+s)*.9-y/h*.25);
  vec3 cor=mix(c0,c1,step(.72,h21(gi*1.7+id)))*(.35+1.5*pow(h21(gi+id*3.),3.)); float topo=smoothstep(3.*UN,0.,h-y)*step(.75,r)*1.2; float ant=step(.86,r)*exp(-pow((f/w-.5)*larg*UN/(1.6*UN),2.))*exp(-pow((h-y)/(5.*UN),2.))*3.;
  return vec4(cor*on*jan*liga*mix(.75,.16,d)+c0*topo*liga*.35+vec3(1.,.12,.08)*ant*liga*(.6+.4*sin(T*3.+id)),1.); }
void main(){ float h=max(0.,wl-xy.y); vec2 q=vec2(xy.x*.0042/UN+T*.035,(xy.y-wl)*.0075/UN); float nv=.55+.6*ns(q)+.35*ns(q*2.1+7.)+.2*ns(q*4.3+3.); vec3 c=vec3(.0026,.0031,.0046)*(1.+1.1*pow(clamp(1.-h/(1100.*UN),0.,1.),2.));
  float larga=exp(-pow((xy.x-${fl(MX)})/(${fl(MX)}*1.05),2.)); c+=c1*.060*lz*exp(-pow(h/(190.*UN),1.15))*nv*larga; c+=c0*.034*lz*exp(-pow(h/(80.*UN),1.))*nv*larga; c+=dcor*dr*exp(-pow(length((xy-dc)/(vec2(${fl(W * .57)},420.*UN))),2.))*(.8+.2*nv);
  if(cid>0.&&xy.y<wl){ vec4 a=fila(34.,262.,1.,1.); c=mix(c,c*.45+a.rgb,a.a); a=fila(44.,206.,.6,2.); c=mix(c,c*.22+a.rgb,a.a); a=fila(56.,120.,.15,3.); c=mix(c,c*.04+a.rgb,a.a); c+=c0*.05*lz*cid*exp(-pow(h/(34.*UN),1.2))*larga; }
  o=vec4(c,1.); }`);
// espelho d'água: relê o que já foi desenhado acima do horizonte, com ondas em perspectiva
const AGUA = G.prog(G.FV, G.HASH + `in vec2 xy; out vec4 o; uniform sampler2D tc; uniform float wl, T; const float UN=${fl(UN)};
vec3 onda(vec2 P, float Z){ vec3 n=vec3(0.); float a=1.; for(int i=0;i<13;i++){ float f=float(i), fr=2.6*pow(1.50,f); vec2 d=normalize(vec2(sin(f*2.4)*.85,1.)); float fade=1./(1.+pow(fr*Z*.0105,2.)), c=cos(dot(P,d)*fr+T*(1.1+f*.8)+f*1.7+.8*sin(P.x*fr*.31+f)); n.xy+=d*c*a*fade; if(i>6) n.z+=c*fade; a*=.85; } return vec3(n.xy*.80,n.z*.30); }
vec3 v(float x, float y, float l){ return textureLod(tc,vec2(x/${fl(W)},1.-max(y,2.)/${fl(H)}),l).rgb; }
void main(){ if(xy.y<wl){ o=vec4(0.); return; } float k=xy.y-wl, d=k/(${fl(H)}-wl), Z=1./(d*.95+.04); vec3 n=onda(vec2((xy.x-${fl(MX)})/(540.*UN)*Z*.55,Z*1.5),Z); float am=mix(2.,46.,pow(d,.8))*UN, br=clamp(n.y*.27+.5,0.,1.), xx=xy.x+(n.x*1.1+n.y*.3)*am*.42, kk=k*(1.+.72*pow(d,1.25)); vec3 c=vec3(0.); float tot=0., lo=mix(.3,3.7,pow(d,.5)), ra=mix(5.,250.,pow(d,1.1))*UN, rx=mix(1.,34.,pow(d,.7))*UN;
  for(int i=0;i<20;i++){ float u=(float(i)+.5)/20.-.5, w=exp(-u*u*5.); c+=v(xx+u*am*.5+(fract(float(i)*.618+.31)-.5)*rx,wl-kk+min(n.y*am*1.5,k*.7)+u*ra,lo)*w; tot+=w; } c/=tot; c*=mix(.84,.66,d)*mix(.26,1.55,br)*(1.+.55*n.z*smoothstep(.03,.4,d));
  vec3 g=vec3(0.); for(int i=0;i<12;i++){ float f=float(i); g+=v(xx+n.x*18.*UN,wl-k-(60.+f*72.)*UN,4.2)*exp(-f*.16); } c+=g*.060*pow(br,3.2)*smoothstep(.02,.5,d); c+=vec3(.0016,.0023,.0036)*(.4+br); c*=smoothstep(0.,5.,k)*.9+.1; o=vec4(max(c,0.),1.); }`);
const QUENTE = hex("#FFB469"), FRIA = hex("#7FA8FF");
function ceu(D, t, { linha, luz = 1, cidade = 0, brilho = 0, cx = MX, cy = H * .3, c0 = QUENTE, c1 = FRIA, dcor = [.012, .0105, .009] }) { D.tela(CEU, { wl: linha, T: t, lz: luz, cid: cidade, dr: brilho, dc: [cx, cy], dcor, c0, c1 }); }
function agua(D, t, { linha }) { D.copia(); D.tela(AGUA, { tc: 0, wl: linha, T: t }, { tex: [G.CO] }); }
