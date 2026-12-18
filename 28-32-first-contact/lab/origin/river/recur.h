/* Observations of the unforced surface. A move introduces a single
 * front only at the newly vacant site. There is no erasure step. */
static inline void rock(Water *w,uint64_t *sea,unsigned e){
    uint64_t both=pair32(e);
    *sea^=both;
    w->now&=*sea; w->ebb&=*sea; w->dry&=*sea;
    advance(w,*sea,*sea&both);
}
static inline int same32(Water a,Water b){
    return a.now==b.now && a.ebb==b.ebb && a.dry==b.dry;
}
static inline void silence(Water *w,uint64_t sea,unsigned n){
    for(unsigned t=0;t<n;t++)advance(w,sea,0);
}
