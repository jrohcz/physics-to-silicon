/* E32 after the original reading. Export complete states rather than a
 * statement of what kind of memory a particular experiment has found. */
#define WATCH 96u
#define RUN_ON 1000003u
typedef struct {
    Water raw[3][4][WATCH];
    Water far[3][4];
    uint64_t activated[45][4][4][12];
    Water distortion[4][4][49][3];
} Past32;
_Static_assert(sizeof(Past32)==153504,"proof format");
static int trace32(Past32 *p,uint64_t sea,int (*guard)(void)){
    for(unsigned law=0;law<3;law++)for(unsigned j=0;j<4;j++){
        Water w={0};
        uint64_t ground=sea;
        unsigned action=law==1?53:91;
        unsigned back=law==1?20:24;
        for(unsigned t=0;t<WATCH;t++){
            if(t==11 || t==back)rock(&w,&ground,action);
            else if(law==2 && (t==36 || t==41))rock(&w,&ground,26);
            else{
                uint64_t pulse=t==0?((j&1u)?EAST32:WEST32):
                               t==4?((j&2u)?EAST32:WEST32):0;
                advance(&w,ground,pulse);
            }
            p->raw[law][j][t]=w;
        }
        if(ground!=sea)return 1;
        for(unsigned t=0;t<RUN_ON;t++){
            advance(&w,sea,0);
            if(!(t&4095u) && guard())return 2;
        }
        p->far[law][j]=w;
    }
    unsigned ord=0;
    for(unsigned e=0;e<128;e++){
        if(!legal(sea,e))continue;
        if(ord>=45 || guard())return 3;
        for(unsigned j=0;j<4;j++)for(unsigned phase=0;phase<4;phase++){
            Water w=p->raw[2][j][54+phase];
            uint64_t substrate=sea;
            rock(&w,&substrate,e);
            for(unsigned k=0;k<12;k++){
                p->activated[ord][j][phase][k]=w.now;
                advance(&w,substrate,0);
            }
        }
        ord++;
    }
    if(ord!=45)return 4;
    for(unsigned j=0;j<4;j++)for(unsigned phase=0;phase<4;phase++){
        Water w=p->raw[2][j][54+phase];
        unsigned cell=0;
        uint64_t wet=sea;
        while(wet){
            uint64_t bit=low(wet);wet-=bit;
            unsigned old=(w.now&bit)?1:(w.ebb&bit)?2:(w.dry&bit)?3:0;
            unsigned copy=0;
            if(cell>=49 || guard())return 5;
            for(unsigned value=0;value<4;value++){
                if(value==old)continue;
                Water q={w.now&~bit,w.ebb&~bit,w.dry&~bit};
                if(value==1)q.now|=bit;
                if(value==2)q.ebb|=bit;
                if(value==3)q.dry|=bit;
                silence(&q,sea,256);
                p->distortion[j][phase][cell][copy++]=q;
            }
            cell++;
        }
        if(cell!=49)return 6;
    }
    return 0;
}
