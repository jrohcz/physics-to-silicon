/* From E17 lines 873-1005,1177-1204. */
/* ============================================================================
 * Raw Ethernet IPv4/UDP Protocol (Magic "2BAI" / "2BOK", Port 9292)
 * ============================================================================ */
typedef struct __attribute__((packed)) {
    uint32_t magic;
    uint32_t seq;
    uint32_t op;
    uint32_t arg0;
    uint32_t arg1;
    uint32_t arg2;
} req_t;

typedef struct __attribute__((packed)) {
    uint32_t magic;
    uint32_t seq;
    uint32_t op;
    uint32_t result;
    uint64_t compute_cycles;
    uint64_t compute_ns;
    uint64_t rapl_pkg_nj;
    uint64_t rapl_pp0_nj;
} rep_t;

static uint8_t g_tx_frame[128] __attribute__((aligned(64)));

static void send_arp_reply(const uint8_t *rx_pkt) {
    uint8_t *f = g_tx_frame;
    memset(f, 0, 60);
    memcpy(f + 0, rx_pkt + 6, 6);
    memcpy(f + 6, g_my_mac, 6);
    f[12] = 0x08; f[13] = 0x06;
    f[14] = 0x00; f[15] = 0x01;
    f[16] = 0x08; f[17] = 0x00;
    f[18] = 6;    f[19] = 4;
    f[20] = 0x00; f[21] = 0x02;
    memcpy(f + 22, g_my_mac, 6);
    memcpy(f + 28, g_my_ip, 4);
    memcpy(f + 32, rx_pkt + 22, 6);
    memcpy(f + 38, rx_pkt + 28, 4);
    nic_send(f, 60);
}

static void send_udp_reply(const uint8_t *rx_pkt, const rep_t *rep) {
    uint8_t *f = g_tx_frame;
    memcpy(f + 0, rx_pkt + 6, 6);
    memcpy(f + 6, g_my_mac, 6);
    f[12] = 0x08; f[13] = 0x00;

    uint16_t udp_len = (uint16_t)(8 + sizeof(rep_t));
    uint16_t ip_len  = (uint16_t)(20 + udp_len);

    uint8_t *ip = f + 14;
    ip[0] = 0x45; ip[1] = 0x00;
    ip[2] = (uint8_t)(ip_len >> 8); ip[3] = (uint8_t)(ip_len & 0xFFU);
    ip[4] = rx_pkt[18]; ip[5] = rx_pkt[19];
    ip[6] = 0x40; ip[7] = 0x00;
    ip[8] = 64;   ip[9] = 17;
    ip[10] = 0;   ip[11] = 0;
    if (rx_pkt[33] == 255) {
        memcpy(ip + 12, g_my_ip, 4);
    } else {
        memcpy(ip + 12, rx_pkt + 30, 4);
    }
    memcpy(ip + 16, rx_pkt + 26, 4);
    uint16_t csum = ip_checksum(ip, 20);
    ip[10] = (uint8_t)(csum >> 8);
    ip[11] = (uint8_t)(csum & 0xFFU);

    uint8_t *udp = f + 34;
    udp[0] = rx_pkt[36]; udp[1] = rx_pkt[37];
    udp[2] = rx_pkt[34]; udp[3] = rx_pkt[35];
    udp[4] = (uint8_t)(udp_len >> 8); udp[5] = (uint8_t)(udp_len & 0xFFU);
    udp[6] = 0; udp[7] = 0;

    memcpy(f + 42, rep, sizeof(rep_t));
    nic_send(f, (uint16_t)(42 + sizeof(rep_t)));
}

__attribute__((section(".text.entry")))
void kmain(void) {
    uint32_t bar0 = pci_read32(0, 22, 3, 0x10);
    g_uart_port = (uint16_t)(bar0 & 0xFFFCU);

    uint64_t pinfo = rdmsr(0xCE);
    uint64_t base_ratio = (pinfo >> 8) & 0xFFULL;
    if (base_ratio >= 8 && base_ratio <= 60) g_tsc_mhz = base_ratio * 100ULL;
    g_rapl_esu = (uint32_t)((rdmsr(0x606) >> 8) & 0x1F);

    puts_raw("\n====================================================================\n");
    puts_raw("=== M92p ZERO-OS L3 CORTICAL BANK (504M) + RING-0 RUP GATE (E17) ===\n");
    puts_raw("====================================================================\n");

    if (nic_init_82579lm() != 0) {
        puts_raw("=== NODE_FAIL ===\n");
        return;
    }
    init_arenas();
    puts_raw("EXP17_NODE_READY IP=10.92.0.10 UDP:9292 (0 OS, 0 TCP, 0 Z3, 0 interrupts)\n");

    uint64_t rpc_total = 0;
    int running = 1;

    while (running) {
        volatile e1000_rx_desc_t *d = &g_rx_ring[g_rx_cur];
        if (!(d->status & 1U)) {
            __asm__ volatile ("pause");
            continue;
        }
        uint16_t len = d->length;
        const uint8_t *pkt = g_rx_bufs + (size_t)g_rx_cur * PKT_BUF_SZ;

        uint16_t etype = (uint16_t)(((uint16_t)pkt[12] << 8) | pkt[13]);

        if (etype == 0x0806 && len >= 42 && pkt[20] == 0x00 && pkt[21] == 0x01) {
            if (pkt[38] == g_my_ip[0] && pkt[39] == g_my_ip[1] &&
                pkt[40] == g_my_ip[2] && pkt[41] == g_my_ip[3]) {
                send_arp_reply(pkt);
            }
        } else if (etype == 0x0800 && len >= 42 + sizeof(req_t) && pkt[23] == 17) {
            uint16_t dport = (uint16_t)(((uint16_t)pkt[36] << 8) | pkt[37]);
            if (dport == 9292) {
                const req_t *req = (const req_t *)(pkt + 42);
                if (req->magic == 0x32424149U) {
                    rep_t rep;
                    rep.magic  = 0x32424F4BU;
                    rep.seq    = req->seq;
                    rep.op     = req->op;
                    rep.result = 0;

                    uint64_t t0  = rdtsc_fast();
                    uint64_t ep0 = rdmsr(0x611) & 0xFFFFFFFFULL;
                    uint64_t ec0 = rdmsr(0x639) & 0xFFFFFFFFULL;

@@DISPATCH@@
                    uint64_t t1  = rdtsc_fast();
                    uint64_t ep1 = rdmsr(0x611) & 0xFFFFFFFFULL;
                    uint64_t ec1 = rdmsr(0x639) & 0xFFFFFFFFULL;

                    uint64_t dcyc = t1 - t0;
                    uint64_t dpkg = (ep1 - ep0) & 0xFFFFFFFFULL;
                    uint64_t dpp0 = (ec1 - ec0) & 0xFFFFFFFFULL;

                    rep.compute_cycles = dcyc;
                    rep.compute_ns     = (dcyc * 1000ULL) / g_tsc_mhz;
                    rep.rapl_pkg_nj    = (dpkg * 1000000000ULL) >> g_rapl_esu;
                    rep.rapl_pp0_nj    = (dpp0 * 1000000000ULL) >> g_rapl_esu;

                    send_udp_reply(pkt, &rep);
done_rpc:
                    rpc_total++;
                }
            }
        }

        d->status = 0;
        mfence();
        uint32_t old = g_rx_cur;
        g_rx_cur = (g_rx_cur + 1U) & (NUM_RX_DESC - 1U);
        nic_w32(E1000_RDT, old);
    }
    puts_raw("=== EXP17_NODE_DONE ===\n");
}
