# Reliance Industries Knowledge Graph

```mermaid
flowchart TD
    e1[Reliance Industries Limited]
    e2[Reliance Retail Ventures]
    e3[Hamleys]
    e4[(ஸ்ল 9,35,000 crore Revenue)]
    e5{{Market Competition}}
    e6((Mukesh D. Ambani))
    e7[Jio]
    e8[Reliance Foundation]
    e9[Disney]
    e10[(₹10,71,174 crore Consolidated ...)]
    e11[(₹79,020 crore Consolidated Net...)]
    e12{{Regulatory Compliance Risk}}
    e13{{Cybersecurity Risk}}
    e14[Reliance Jio Infocomm]
    e15[(₹1,32,069 crore Revenue)]
    e16[(₹23,331 crore Net Profit)]
    e17{{Telecom Competition}}
    e18[Mumbai]
    e19[JioPhone]
    e20((Akash M. Ambani))
    e21[Reliance O2C Oil to Chemicals]
    e22[(₹5,76,429 crore Revenue)]
    e23[(₹32,943 crore Net Profit)]
    e24{{Commodity Price Volatility}}
    e25[Jamnagar]
    e26[Petrochemicals]
    e27[Reliance New Energy]
    e28[(₹15,000 crore Investment)]
    e29[(Growing Segment)]
    e30{{Technology Disruption}}
    e31[Gujarat]
    e32[Solar Panels]
    e33[Viacom18 Media]
    e34[(₹12,500 crore Revenue)]
    e35[(₹1,200 crore Profit)]
    e36{{Content Competition}}
    e37[Mumbai]
    e38[JioCinema]
    e39[Vision Express]
    e40[(₹500 crore Revenue)]
    e41[500+ stores]
    e42[Reliance Brands Limited RBL]
    e43[(₹8,500 crore Revenue)]
    e44[Burberry, Hugo Boss, Armani, S...]
    e45[Reliance Grocery Smart & Fresh]
    e46[(₹45,000 crore Revenue)]
    e47[3,000+ stores]
    e48[Fashion & Lifestyle Trends]
    e49[(₹25,000 crore Revenue)]
    e50[2,500+ stores]
    e51[Reliance Digital]
    e52[(₹35,000 crore Revenue)]
    e53[8,500+ stores]
    e54[JioMart]
    e55[(₹18,000 crore GMV)]
    e56[Pan-India online delivery]
    e57[AJIO]
    e58[(₹5,000 crore GMV)]
    e59[Fashion E-commerce]
    e60[(₹11,156 crore Retail Net Profi...)]
    e61[Oil and Gas]
    e62[Digital Services]
    e63[New Energy]
    e64[Media and Entertainment]

    e6 -->|MANAGES| e1
    e1 -->|OWNS| e2
    e1 -->|OWNS| e14
    e1 -->|OWNS| e21
    e1 -->|OWNS| e27
    e1 -->|OWNS| e33
    e1 -->|OWNS| e7
    e2 -->|OWNS| e3
    e1 -->|OWNS| e8
    e1 -->|PARTNERED_WITH| e9
    e2 -->|OWNS| e39
    e2 -->|OWNS| e42
    e2 -->|OWNS| e45
    e2 -->|OWNS| e48
    e2 -->|OWNS| e51
    e2 -->|OWNS| e54
    e2 -->|OWNS| e57
    e1 -->|REPORTED_AMOUNT| e10
    e1 -->|REPORTED_AMOUNT| e11
    e1 -->|FACES_RISK| e12
    e1 -->|FACES_RISK| e13
    e14 -->|REPORTED_AMOUNT| e15
    e14 -->|REPORTED_AMOUNT| e16
    e14 -->|FACES_RISK| e17
    e14 -->|LOCATED_IN| e18
    e14 -->|PRODUCES| e19
    e20 -->|MANAGES| e14
    e21 -->|REPORTED_AMOUNT| e22
    e21 -->|REPORTED_AMOUNT| e23
    e21 -->|FACES_RISK| e24
    e21 -->|LOCATED_IN| e25
    e21 -->|PRODUCES| e26
    e27 -->|REPORTED_AMOUNT| e28
    e27 -->|REPORTED_AMOUNT| e29
    e27 -->|FACES_RISK| e30
    e27 -->|LOCATED_IN| e31
    e27 -->|PRODUCES| e32
    e33 -->|REPORTED_AMOUNT| e34
    e33 -->|REPORTED_AMOUNT| e35
    e33 -->|FACES_RISK| e36
    e33 -->|LOCATED_IN| e37
    e33 -->|PRODUCES| e38
    e39 -->|REPORTED_AMOUNT| e40
    e39 -->|PRODUCES| e41
    e42 -->|REPORTED_AMOUNT| e43
    e42 -->|PRODUCES| e44
    e45 -->|REPORTED_AMOUNT| e46
    e45 -->|PRODUCES| e47
    e48 -->|REPORTED_AMOUNT| e49
    e48 -->|PRODUCES| e50
    e51 -->|REPORTED_AMOUNT| e52
    e51 -->|PRODUCES| e53
    e54 -->|REPORTED_AMOUNT| e55
    e54 -->|PRODUCES| e56
    e57 -->|REPORTED_AMOUNT| e58
    e57 -->|PRODUCES| e59
    e2 -->|REPORTED_AMOUNT| e60
    e1 -->|OPERATES_IN| e61
    e1 -->|OPERATES_IN| e62
    e1 -->|OPERATES_IN| e63
    e1 -->|OPERATES_IN| e64
    e1 -->|REPORTED_AMOUNT| e4
    e1 -->|FACES_RISK| e5

    %% Styling
    classDef company fill:#FF6B6B,stroke:#333,stroke-width:2px,color:#fff
    classDef risk fill:#FFE66D,stroke:#333,stroke-width:2px,color:#333
    classDef amount fill:#4ECDC4,stroke:#333,stroke-width:2px,color:#fff
    classDef person fill:#95E1D3,stroke:#333,stroke-width:2px,color:#333

    class e1,e2,e3,e7,e8,e9,e14,e21,e27,e33,e39,e42,e45,e48,e51,e54,e57 company
    class e5,e12,e13,e17,e24,e30,e36 risk
    class e4,e10,e11,e15,e16,e22,e23,e28,e29,e34,e35,e40,e43,e46,e49,e52,e55,e58,e60 amount
    class e6,e20 person
```

## Legend

| Shape | Entity Type |
|-------|-------------|
| Rectangle (🔴 Red) | Company |
| Hexagon (🟡 Yellow) | Risk Factor |
| Stadium (🔵 Navy Blue) | Dollar Amount |
| Circle (🟢 Mint) | Person |
