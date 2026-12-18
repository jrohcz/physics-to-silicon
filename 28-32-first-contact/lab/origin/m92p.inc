/* M92p. Extracted from 2B E17, lines 24-27, 29-101, 189-435. */
#include <stdint.h>
#include <stddef.h>
#include <immintrin.h>


static uint16_t g_uart_port = 0;
static uint64_t g_arena_ptr = 0x04000000ULL; /* Starts at 64 MiB physical Write-Back DDR3 */
static uint64_t g_tsc_mhz   = 2900;
static uint32_t g_rapl_esu  = 16;

static const uint8_t g_my_ip[4] = { 10, 92, 0, 10 };

void *memset(void *dst, int c, size_t n) {
    uint8_t *p = (uint8_t *)dst;
    for (size_t i = 0; i < n; i++) p[i] = (uint8_t)c;
    return dst;
}
void *memcpy(void *dst, const void *src, size_t n) {
    uint8_t *d = (uint8_t *)dst;
    const uint8_t *s = (const uint8_t *)src;
    for (size_t i = 0; i < n; i++) d[i] = s[i];
    return dst;
}

static void *arena_alloc(uint64_t bytes, uint64_t align) {
    if (align < 64) align = 64;
    uint64_t p = (g_arena_ptr + align - 1ULL) & ~(align - 1ULL);
    g_arena_ptr = p + bytes;
    return (void *)p;
}

static inline void outb(uint16_t port, uint8_t val) {
    __asm__ volatile ("outb %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint8_t inb(uint16_t port) {
    uint8_t v;
    __asm__ volatile ("inb %1, %0" : "=a"(v) : "Nd"(port));
    return v;
}
static inline void outl(uint16_t port, uint32_t val) {
    __asm__ volatile ("outl %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint32_t inl(uint16_t port) {
    uint32_t v;
    __asm__ volatile ("inl %1, %0" : "=a"(v) : "Nd"(port));
    return v;
}
static inline uint32_t pci_read32(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t reg) {
    uint32_t addr = 0x80000000U | ((uint32_t)bus << 16) | ((uint32_t)dev << 11) |
                    ((uint32_t)fn << 8) | (reg & 0xFCU);
    outl(0x0CF8, addr);
    return inl(0x0CFC);
}
static inline void pci_write32(uint8_t bus, uint8_t dev, uint8_t fn, uint8_t reg, uint32_t val) {
    uint32_t addr = 0x80000000U | ((uint32_t)bus << 16) | ((uint32_t)dev << 11) |
                    ((uint32_t)fn << 8) | (reg & 0xFCU);
    outl(0x0CF8, addr);
    outl(0x0CFC, val);
}
static inline uint64_t rdtsc_fast(void) {
    uint32_t lo, hi;
    __asm__ volatile ("rdtsc" : "=a"(lo), "=d"(hi));
    return ((uint64_t)hi << 32) | lo;
}
static inline uint64_t rdmsr(uint32_t msr) {
    uint32_t lo, hi;
    __asm__ volatile ("rdmsr" : "=a"(lo), "=d"(hi) : "c"(msr));
    return ((uint64_t)hi << 32) | lo;
}
static inline void mfence(void) {
    __asm__ volatile ("mfence" : : : "memory");
}
static void delay_ms(uint64_t ms) {
    uint64_t t0 = rdtsc_fast();
    uint64_t wait = ms * g_tsc_mhz * 1000ULL;
    while ((rdtsc_fast() - t0) < wait) __asm__ volatile ("pause");
}
/* ============================================================================
 * UART Output (Intel AMT SOL PCI 00:16.3)
 * ============================================================================ */
__attribute__((noinline))
static void uart_putc(char c) {
    if (!g_uart_port) return;
    for (int i = 0; i < 60000; i++) {
        if (inb(g_uart_port + 5) & 0x20) break;
    }
    outb(g_uart_port, (uint8_t)c);
}
__attribute__((noinline))
static void puts_raw(const char *s) {
    while (*s) {
        if (*s == '\n') uart_putc('\r');
        uart_putc(*s++);
    }
}
__attribute__((noinline))
static void put_hex(uint64_t v, int digits) {
    static const char hx[] = "0123456789ABCDEF";
    for (int i = (digits - 1) * 4; i >= 0; i -= 4) uart_putc(hx[(v >> i) & 0xF]);
}
__attribute__((noinline))
static void put_dec(uint64_t v) {
    char buf[24];
    int n = 0;
    if (v == 0) { uart_putc('0'); return; }
    while (v > 0) { buf[n++] = (char)('0' + (v % 10)); v /= 10; }
    while (n--) uart_putc(buf[n]);
}

/* ============================================================================
 * Intel 82579LM (PCI 00:19.0) Bare-Metal Driver (AMT-safe!)
 * ============================================================================ */
#define E1000_CTRL      0x0000
#define E1000_STATUS    0x0008
#define E1000_CTRL_EXT  0x0018
#define E1000_ICR       0x00C0
#define E1000_IMC       0x00D8
#define E1000_RCTL      0x0100
#define E1000_TCTL      0x0400
#define E1000_TIPG      0x0410
#define E1000_RDBAL     0x2800
#define E1000_RDBAH     0x2804
#define E1000_RDLEN     0x2808
#define E1000_RDH       0x2810
#define E1000_RDT       0x2818
#define E1000_RDTR      0x2820
#define E1000_RXDCTL    0x2828
#define E1000_RADV      0x282C
#define E1000_TDBAL     0x3800
#define E1000_TDBAH     0x3804
#define E1000_TDLEN     0x3808
#define E1000_TDH       0x3810
#define E1000_TDT       0x3818
#define E1000_TXDCTL    0x3828
#define E1000_TARC0     0x3840
#define E1000_RXCSUM    0x5000
#define E1000_RFCTL     0x5008
#define E1000_RAL0      0x5400
#define E1000_RAH0      0x5404

#define NUM_RX_DESC 64
#define NUM_TX_DESC 64
#define PKT_BUF_SZ  2048

typedef struct __attribute__((packed)) {
    uint64_t addr;
    uint16_t length;
    uint16_t csum;
    uint8_t  status;
    uint8_t  errors;
    uint16_t special;
} e1000_rx_desc_t;

typedef struct __attribute__((packed)) {
    uint64_t addr;
    uint16_t length;
    uint8_t  cso;
    uint8_t  cmd;
    uint8_t  status;
    uint8_t  css;
    uint16_t special;
} e1000_tx_desc_t;

static volatile uint8_t *g_nic_mmio = NULL;
static volatile e1000_rx_desc_t *g_rx_ring = NULL;
static volatile e1000_tx_desc_t *g_tx_ring = NULL;
static uint8_t *g_rx_bufs = NULL;
static uint8_t *g_tx_bufs = NULL;
static uint32_t g_rx_cur = 0;
static uint32_t g_tx_cur = 0;
static uint8_t  g_my_mac[6];

static inline uint32_t nic_r32(uint32_t reg) {
    return *(const volatile uint32_t *)(g_nic_mmio + reg);
}
static inline void nic_w32(uint32_t reg, uint32_t val) {
    *(volatile uint32_t *)(g_nic_mmio + reg) = val;
}

__attribute__((noinline))
static int nic_init_82579lm(void) {
    uint32_t id = pci_read32(0, 25, 0, 0x00);
    uint32_t bar0 = pci_read32(0, 25, 0, 0x10);
    uint32_t cmd = pci_read32(0, 25, 0, 0x04);
    if ((id & 0xFFFFU) != 0x8086U) return -1;

    pci_write32(0, 25, 0, 0x04, (cmd & 0xFFFF0000U) | ((cmd | 0x0406U) & 0xFFFFU));
    g_nic_mmio = (volatile uint8_t *)(uint64_t)(bar0 & 0xFFFFFFF0U);

    uint32_t pre_ctrl = nic_r32(E1000_CTRL);
    uint32_t ral = nic_r32(E1000_RAL0);
    uint32_t rah = nic_r32(E1000_RAH0);
    g_my_mac[0] = (uint8_t)(ral & 0xFFU);
    g_my_mac[1] = (uint8_t)((ral >> 8) & 0xFFU);
    g_my_mac[2] = (uint8_t)((ral >> 16) & 0xFFU);
    g_my_mac[3] = (uint8_t)((ral >> 24) & 0xFFU);
    g_my_mac[4] = (uint8_t)(rah & 0xFFU);
    g_my_mac[5] = (uint8_t)((rah >> 8) & 0xFFU);

    nic_w32(E1000_IMC, 0xFFFFFFFFU);
    nic_w32(E1000_RCTL, 0);
    nic_w32(E1000_TCTL, 0);
    (void)nic_r32(E1000_STATUS);
    delay_ms(10);

    for (int k = 0; k < 200; k++) {
        uint32_t extcnf = nic_r32(0x00F00);
        nic_w32(0x00F00, extcnf | 0x20U);
        if (nic_r32(0x00F00) & 0x20U) break;
        delay_ms(1);
    }
    (void)pci_read32(0, 25, 0, 0x00);

    nic_w32(E1000_CTRL, (pre_ctrl & ~(1U << 31)) | (1U << 26));
    delay_ms(25);

    nic_w32(E1000_IMC, 0xFFFFFFFFU);
    (void)nic_r32(E1000_ICR);
    nic_w32(E1000_CTRL_EXT, nic_r32(E1000_CTRL_EXT) | (1U << 28));
    nic_w32(E1000_CTRL, nic_r32(E1000_CTRL) | (1U << 6));
    (void)nic_r32(E1000_STATUS);
    delay_ms(5);

    uint32_t ral2 = nic_r32(E1000_RAL0);
    uint32_t rah2 = nic_r32(E1000_RAH0);
    if ((ral2 | (rah2 & 0xFFFFU)) == 0) {
        nic_w32(E1000_RAL0, ral);
        nic_w32(E1000_RAH0, rah | (1U << 31));
    }

    g_rx_ring = (volatile e1000_rx_desc_t *)arena_alloc(NUM_RX_DESC * sizeof(e1000_rx_desc_t), 4096);
    g_tx_ring = (volatile e1000_tx_desc_t *)arena_alloc(NUM_TX_DESC * sizeof(e1000_tx_desc_t), 4096);
    g_rx_bufs = (uint8_t *)arena_alloc(NUM_RX_DESC * PKT_BUF_SZ, 4096);
    g_tx_bufs = (uint8_t *)arena_alloc(NUM_TX_DESC * PKT_BUF_SZ, 4096);

    memset((void *)g_rx_ring, 0, NUM_RX_DESC * sizeof(e1000_rx_desc_t));
    memset((void *)g_tx_ring, 0, NUM_TX_DESC * sizeof(e1000_tx_desc_t));
    memset((void *)g_rx_bufs, 0, NUM_RX_DESC * PKT_BUF_SZ);
    for (int i = 0; i < NUM_RX_DESC; i++) {
        g_rx_ring[i].addr = (uint64_t)(g_rx_bufs + (size_t)i * PKT_BUF_SZ);
        g_rx_ring[i].status = 0;
    }
    for (int i = 0; i < NUM_TX_DESC; i++) {
        g_tx_ring[i].addr = (uint64_t)(g_tx_bufs + (size_t)i * PKT_BUF_SZ);
        g_tx_ring[i].status = 1;
    }
    mfence();

    nic_w32(E1000_RFCTL, nic_r32(E1000_RFCTL) & ~(1U << 15));
    nic_w32(E1000_RXCSUM, 0);

    uint64_t rxp = (uint64_t)g_rx_ring;
    nic_w32(E1000_RDBAL, (uint32_t)(rxp & 0xFFFFFFFFU));
    nic_w32(E1000_RDBAH, (uint32_t)(rxp >> 32));
    nic_w32(E1000_RDLEN, NUM_RX_DESC * 16U);
    nic_w32(E1000_RDH, 0);
    nic_w32(E1000_RDT, 0);
    nic_w32(E1000_RDTR, 0);
    nic_w32(E1000_RADV, 0);
    nic_w32(E1000_RXDCTL, 0x01010000U);
    g_rx_cur = 0;

    nic_w32(0x3004, nic_r32(0x3004) | 0x00050000U);

    uint64_t txp = (uint64_t)g_tx_ring;
    nic_w32(E1000_TDBAL, (uint32_t)(txp & 0xFFFFFFFFU));
    nic_w32(E1000_TDBAH, (uint32_t)(txp >> 32));
    nic_w32(E1000_TDLEN, NUM_TX_DESC * 16U);
    nic_w32(E1000_TDH, 0);
    nic_w32(E1000_TDT, 0);
    nic_w32(0x3820, 0);
    nic_w32(0x382C, 0);
    nic_w32(E1000_TXDCTL, 0x01410000U);
    nic_w32(0x3928,       0x01410000U);
    nic_w32(E1000_TARC0, (nic_r32(E1000_TARC0) & ~0x7FFU) | 0x00200403U);
    nic_w32(0x3940, nic_r32(0x3940) | 1U);
    nic_w32(E1000_TIPG, 0x00602008U);
    g_tx_cur = 0;

    nic_w32(E1000_RCTL, (1U << 1) | (1U << 3) | (1U << 4) | (1U << 15) | (1U << 26));
    (void)nic_r32(E1000_STATUS);
    nic_w32(E1000_RDT, NUM_RX_DESC - 1U);

    nic_w32(E1000_TCTL, 0x3103F0FAU);
    (void)nic_r32(E1000_STATUS);

    puts_raw("[NIC] 82579LM UP MAC=");
    for (int i = 0; i < 6; i++) { if (i) puts_raw(":"); put_hex(g_my_mac[i], 2); }
    puts_raw("\n");
    return 0;
}

static void nic_send(const void *frame, uint16_t len) {
    uint32_t idx = g_tx_cur;
    uint8_t *buf = g_tx_bufs + (size_t)idx * PKT_BUF_SZ;
    memcpy(buf, frame, len);
    g_tx_ring[idx].addr = (uint64_t)buf;
    g_tx_ring[idx].length = len;
    g_tx_ring[idx].cso = 0;
    g_tx_ring[idx].css = 0;
    g_tx_ring[idx].special = 0;
    g_tx_ring[idx].status = 0;
    g_tx_ring[idx].cmd = 0x01 | 0x02 | 0x08;
    mfence();
    g_tx_cur = (idx + 1U) & (NUM_TX_DESC - 1U);
    for (int k = 0; k < 2000; k++) {
        if (!(nic_r32(0x05B54) & 0x01000000U)) break;
        __asm__ volatile ("pause");
    }
    nic_w32(E1000_TDT, g_tx_cur);
    for (uint32_t spin = 0; spin < 5000000U; spin++) {
        if (g_tx_ring[idx].status & 1U) break;
    }
}

static uint16_t ip_checksum(const uint8_t *hdr, int len) {
    uint32_t sum = 0;
    for (int i = 0; i < len; i += 2) {
        sum += ((uint32_t)hdr[i] << 8) | (uint32_t)hdr[i + 1];
    }
    while (sum >> 16) sum = (sum & 0xFFFFU) + (sum >> 16);
    return (uint16_t)(~sum);
}

