/* Post hoc at the end of 32H. Reuse the complete x86-equivalent
 * day graph and transformation enumeration used for the grammar test.
 * First classify the state requirement, then see which single sites work. */
#define main run_strict_enumeration
#include "rain_speech_test.c"
#undef main

/* Argument: starting class, then (successor on 0, successor on 1)
 * for each of the four distinguishable classes of the actual rhythm.
 * Each state has a different next pair of answers. */
static uint8_t target[4][2];
static unsigned start;
static int fits(const uint8_t *a, const uint8_t *b, unsigned head, int skip, uint64_t *sites) {
    const uint8_t *act[2]={a,b};
    uint8_t color[STATES]={0},q[STATES];
    unsigned tail=0;
    if(skip){
        for(int x=0;x<2;x++)for(int y=0;y<2;y++){
            unsigned s=act[y][act[x][head]];
            unsigned c=1+target[target[start][x]][y];
            if(color[s]&&color[s]!=c)return 0;
            if(!color[s]){color[s]=(uint8_t)c;q[tail++]=(uint8_t)s;}
        }
    }else{
        color[head]=(uint8_t)(start+1);
        q[tail++]=(uint8_t)head;
    }
    for(unsigned i=0;i<tail;i++){
        unsigned v=q[i];
        for(unsigned x=0;x<2;x++){
            unsigned s=act[x][v], c=1+target[color[v]-1][x];
            if(!color[s]){color[s]=(uint8_t)c;q[tail++]=(uint8_t)s;}
            if(color[s]!=c)return 0;
        }
    }
    if(sites) {
        sites[0]=sites[1]=~(uint64_t)0;
        for(unsigned j=0;j<tail;j++)for(unsigned x=0;x<2;x++){
            unsigned s=q[j], end=act[x][s];
            unsigned desired=((color[s]-1)>>(1-x))&1;
            uint64_t same=desired ? water[end].now : ~water[end].now;
            sites[0]&=same; sites[1]&=~same;
        }
    }
    return 1;
}
int main(int argc,char **argv){
    if((argc!=2&&argc!=3)||strlen(argv[1])!=9)return 2;
    for(int k=0;k<9;k++)if(argv[1][k]<'0'||argv[1][k]>'3')return 2;
    start=(unsigned)(argv[1][0]-'0');
    for(int k=0;k<8;k++)target[k/2][k%2]=(uint8_t)(argv[1][k+1]-'0');
    /* Four distinct required classes after all 2-bit prefixes.
       Thus: distinct maps, at least four states. Class start itself
       occurs again after two words. From that point on, a weak solution
       is a full solution prepared by some weather. */
    unsigned mask=0;
    for(int i=0;i<4;i++)mask|=1u<<target[target[start][i>>1]][i&1];
    if(mask!=15)return 3;
    unsigned long long examined=0,placements=0,ok=0;
    unsigned nphase=0;
    for(unsigned code=0;code<=65535;code++){
        if(argc==3&&code!=0xa6f5)continue; /* known positive controls */
        graph(code);
        if(n<4)continue;
        all_maps();
        nphase++;
        for(int a=0;a<count;a++)for(int b=0;b<count;b++)if(a!=b){
            const uint8_t *f=letters[a].to,*g=letters[b].to;
            examined++;
            unsigned where=0;
            uint64_t sites[2];
            for(unsigned k=0;k<n;k++){
                placements++;
                if(fits(f,g,k,0,sites)){
                    where|=1u<<k;
                    if(sites[0]||sites[1])
                        printf("%04x %d %d %d %016llx %016llx\n",code,a,b,(int)k,
                            (unsigned long long)sites[0],(unsigned long long)sites[1]);
                }
            }
            if(where){
                ok++;
                if(fits(f,g,0,1,sites)&&(sites[0]||sites[1]))
                    printf("%04x %d %d -1 %016llx %016llx\n",code,a,b,
                        (unsigned long long)sites[0],(unsigned long long)sites[1]);
            }
        }
    }
    printf("phases %u pairs %llu placements %llu valid %llu\n",nphase,examined,placements,ok);
    return 0;
}
