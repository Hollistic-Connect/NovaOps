# 🧭 Ownership Matrix – Entity-by-Entity Control & Voting Rights

This document maps every MystiConnect-related and private domain entity, including:

- Ownership %  
- Founder roles and equity type  
- Vesting schedule  
- Voting rights  
- Override permissions  
- NovaOps enforcement tier

---

## LEGEND

| Symbol | Meaning |
|--------|---------|
| ✅     | Has full access/control immediately |
| ⏳     | Under vesting period (see notes) |
| ❌     | No equity, no access |
| 🔒     | Dylan-only override control |
| 🧱     | Firewalled from MystiConnect shared structure |

---

## 🌐 MYSTICONNECT-RELATED ENTITIES (Shared 65 / 20 / 15 Ownership)

| Entity                | Dylan | Landon | Bruce | Notes |
|-----------------------|-------|--------|-------|-------|
| MystiConnect Inc.     | ✅ 65% | ⏳ 20% → 33% | ⏳ 15% → 33% | C-Corp (Delaware), app + AI |
| MystiLounge LLC       | ✅ 65% | ⏳ 20% | ⏳ 15% | Lounge, café, wellness |
| MystiFestival LLC     | ✅ 65% | ⏳ 20% | ⏳ 15% | Festivals + events |
| MystiBrand LLC        | ✅ 65% | ⏳ 20% | ⏳ 15% | IP holding (brand + AI) |
| MystiFarm LLC         | ✅ 65% | ⏳ 20% | ⏳ 15% | Impact + food forest (2026) |

**Vesting Rules**  
- **Landon:** 1-year cliff starting from lounge launch  
- **Bruce:** 2-year linear vesting starting after school completion  
- NovaOps tracks each founder's `vesting_progress.json` and escalates violations

---

## 🔒 DYLAN-ONLY ENTITIES (Fully Private Domains)

| Entity                | Dylan | Landon | Bruce | Notes |
|-----------------------|-------|--------|-------|-------|
| NovaOps LLC           | 🔒 100% | ❌ | ❌ | Ops, backend, AI automation |
| Seybold Real Estate LLC | 🔒 100% | ❌ | ❌ | Owns all real estate |
| MystiGrow LLC         | 🔒 100% | ❌ | ❌ | Mushroom cultivation |
| Grow Truck (planned)  | 🔒 Dylan-majority | Potential roles TBD | TBD | Separate entity from core grow ops |

NovaOps **cannot grant access**, voting rights, or task control in these domains unless **explicit override is confirmed by Dylan**.

---

## 🎛️ FUNCTIONAL CONTROL MATRIX

| Role/Right                        | Dylan | Landon | Bruce | Enforced By |
|----------------------------------|-------|--------|-------|-------------|
| AI prompt stack injection        | ✅    | ⏳     | ⏳    | NovaOps internal lock |
| Financial routing override       | ✅    | ❌     | ❌    | NovaOps + root ledger |
| Real estate decisions            | ✅    | ❌     | ❌    | Seybold Real Estate only |
| Festival vendor contracts        | ✅    | ⏳     | ⏳    | NovaOps agent escalation |
| Brand/campaign messaging approval| ✅    | ⏳     | ❌    | NovaOps + Creative AI |
| NovaOps architecture changes     | ✅    | ❌     | ❌    | AI-core locked |
| Revenue distribution scheduling  | ✅    | ⏳     | ⏳    | Memory + legal protocol |
| Mushroom grow product release    | ✅    | ❌     | ❌    | MystiGrow internal |

---

## 🔐 NOVAOPS SYSTEM TIER ENFORCEMENT

| Tier       | Description |
|------------|-------------|
| **Tier 1** | Dylan's override domain — only Dylan can change memory, commands, or permissions |
| **Tier 2** | Shared 65/20/15 domains — NovaOps applies trust-based access + vesting logic |
| **Tier 3** | Advisory-only — NovaOps may suggest or inform, but cannot act (e.g., future grow truck equity partners) |

---

## 📂 AI Enforcement Logic

- **NovaOps auto-locks:** any unauthorized access, command conflict, or task request outside assigned domain
- **Weekly compliance check:** confirms task control matches current equity + trust structure
- **Memory log snapshots:** generated for every role-based access point or override attempt
- **Override breach escalation:** if override issued outside allowed tier, system pauses + alerts Dylan

---

## ✅ SUMMARY

This matrix defines:

- Who owns what  
- Who can decide what  
- When NovaOps must enforce control  
- How equity, roles, and vesting guide all permissions

> Structure is sovereignty.  
> And NovaOps is the **keeper of that sovereignty.** 