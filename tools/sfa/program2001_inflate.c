/* Built with: clang --target=powerpc-unknown-eabi -mcpu=750 -O2 -ffreestanding -fno-builtin, linked at 0x80001900. */
/* Our own small DEFLATE decoder. zinf(src,len,dst,outlen): zlib stream at src. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef struct { const u8*p; u32 b; int n; u8*o; } S;
typedef struct { u16 c[16]; u16 s[288]; } H;
static const u16 LB[29]={3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258};
static const u8 LX[29]={0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0};
static const u16 DB[30]={1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577};
static const u8 OR[19]={16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15};
static u32 bits(S*s,int n){ u32 v; while(s->n<n){ s->b|=(u32)*s->p++<<s->n; s->n+=8;} v=s->b&((1u<<n)-1); s->b>>=n; s->n-=n; return v; }
static int dec(S*s,const H*h){ int code=0,first=0,idx=0,l; for(l=1;l<16;l++){ int c; if(!s->n){ s->b=*s->p++; s->n=8; } code|=s->b&1; s->b>>=1; s->n--; c=h->c[l]; if(code-c<first) return h->s[idx+code-first]; idx+=c; first+=c; first<<=1; code<<=1;} return -1; }
static void mk(H*h,const u8*l,int n){ int i; u16 of[16]; for(i=0;i<16;i++) h->c[i]=0; for(i=0;i<n;i++) h->c[l[i]]++; h->c[0]=0; of[1]=0; for(i=1;i<15;i++) of[i+1]=of[i]+h->c[i]; for(i=0;i<n;i++) if(l[i]) h->s[of[l[i]]++]=i; }
int zinf(const u8*src,int len,u8*dst,int*outlen){
  S s; H L,D; u8 l[320]; int last,t,i;
  s.p=src+2; s.b=0; s.n=0; s.o=dst;
  do{ last=bits(&s,1); t=bits(&s,2);
    if(t==0){ int n; s.b=0; s.n=0; n=s.p[0]|s.p[1]<<8; s.p+=4; while(n--) *s.o++=*s.p++; continue; }
    if(t==1){ for(i=0;i<144;i++) l[i]=8; for(;i<256;i++) l[i]=9; for(;i<280;i++) l[i]=7; for(;i<288;i++) l[i]=8; mk(&L,l,288); for(i=0;i<30;i++) l[i]=5; mk(&D,l,30); }
    else { int nl=bits(&s,5)+257,nd=bits(&s,5)+1,nc=bits(&s,4)+4; for(i=0;i<19;i++) l[i]=0; for(i=0;i<nc;i++) l[OR[i]]=bits(&s,3); mk(&L,l,19);
      for(i=0;i<nl+nd;){ int c=dec(&s,&L),v=0,r; if(c<16){ l[i++]=c; continue; } if(c==16){ v=l[i-1]; r=3+bits(&s,2);} else if(c==17) r=3+bits(&s,3); else r=11+bits(&s,7); while(r--) l[i++]=v; }
      mk(&D,l+nl,nd); mk(&L,l,nl); }
    for(;;){ int c=dec(&s,&L); if(c<256){ if(c<0) goto end; *s.o++=c; continue; } if(c==256) break; c-=257;
      { int n=LB[c]+bits(&s,LX[c]),d=dec(&s,&D); const u8*q; d=DB[d]+bits(&s,d<4?0:(d>>1)-1); q=s.o-d; while(n--) *s.o++=*q++; } }
  }while(!last);
end: *outlen=s.o-dst; return 0; }
