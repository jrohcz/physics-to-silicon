/* User-selected initial conditions only. The named physical surface and
 * the dynamics are fixed. 16 bits of phase, then 8 to 48 B/F events. */
typedef struct {Water sample[48];} Show32;
static int show_rain32(Show32 *out,Rails32 *r,uint64_t sea,const uint8_t *packet,unsigned len,
                       int (*guard)(void)){
    if(len<3u || len>8u || !sea || guard())return 0;
    const unsigned days=(len-2u)*8u;
    Water basin={0},orbit=ring_start32(((unsigned)packet[0]<<8)|packet[1],16);
    memset(r->line,0,sizeof(r->line));
    for(unsigned j=0;j<days;j++){
        unsigned bit=(packet[2+(j>>3)]>>(7u-(j&7u)))&1u;
        pour32(r->line,j,bit);
    }
    for(unsigned j=0;j<days;j++){
        if(guard())return 0;
        for(unsigned t=0;t<16;t++)scene32(&basin,&orbit,r,sea);
        out->sample[j]=basin;
    }
    return guard()?0:(int)days;
}
