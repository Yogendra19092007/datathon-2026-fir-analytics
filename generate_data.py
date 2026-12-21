#!/usr/bin/env python3
"""
generate_data.py
Generates a comprehensive synthetic crime dataset for Karnataka, India.
Outputs: dashboard_data.json

Uses ONLY Python standard library — no external dependencies.
"""

import json
import random
import math
import datetime
from collections import defaultdict, Counter

# ── Seed for reproducibility ─────────────────────────────────────────────────
random.seed(42)

# ── Constants ─────────────────────────────────────────────────────────────────

CATEGORIES = [
    "Theft", "Burglary", "Robbery", "Assault", "Murder", "Cybercrime",
    "Domestic Violence", "Drug Offence", "Kidnapping", "Fraud",
    "Sexual Assault", "Vehicle Theft", "Chain Snatching", "Property Dispute"
]

DISTRICTS = {
    "Bengaluru Urban": {"lat": 12.97, "lon": 77.59},
    "Mysuru":          {"lat": 12.30, "lon": 76.65},
    "Mangaluru":       {"lat": 12.87, "lon": 74.88},
    "Hubballi-Dharwad":{"lat": 15.36, "lon": 75.12},
    "Belagavi":        {"lat": 15.85, "lon": 74.50},
    "Kalaburagi":      {"lat": 17.33, "lon": 76.83},
    "Davanagere":      {"lat": 14.47, "lon": 75.92},
    "Shivamogga":      {"lat": 13.93, "lon": 75.56},
    "Tumakuru":        {"lat": 13.34, "lon": 77.10},
    "Ballari":         {"lat": 15.15, "lon": 76.93},
    "Raichur":         {"lat": 16.21, "lon": 77.36},
    "Hassan":          {"lat": 13.01, "lon": 76.10},
    "Udupi":           {"lat": 13.34, "lon": 74.75},
    "Vijayapura":      {"lat": 16.83, "lon": 75.72},
    "Chitradurga":     {"lat": 14.23, "lon": 76.40},
}

STATIONS = {
    "Bengaluru Urban": [
        "Cubbon Park PS", "Whitefield PS", "Koramangala PS",
        "Indiranagar PS", "Jayanagar PS"
    ],
    "Mysuru": [
        "Devaraja PS", "Nazarbad PS", "V.V. Puram PS", "Jayalakshmipuram PS"
    ],
    "Mangaluru": [
        "Pandeshwar PS", "Barke PS", "Kadri PS", "Surathkal PS"
    ],
    "Hubballi-Dharwad": [
        "Vidyanagar PS", "Gokul Road PS", "Keshwapur PS", "Dharwad PS"
    ],
    "Belagavi": [
        "Tilakwadi PS", "Market PS", "Camp PS", "Shahapur PS"
    ],
    "Kalaburagi": [
        "Brahmapur PS", "Supermarket PS", "Mominpura PS", "Jewargi Colony PS"
    ],
    "Davanagere": [
        "Davanagere PS", "Vidyanagar PS", "Hadadi Road PS"
    ],
    "Shivamogga": [
        "Doddapet PS", "Gandhi Bazaar PS", "Kuvempu Nagar PS"
    ],
    "Tumakuru": [
        "Tumakuru Town PS", "SS Puram PS", "Kyathasandra PS"
    ],
    "Ballari": [
        "Ballari Town PS", "Cowl Bazaar PS", "Gandhinagar PS"
    ],
    "Raichur": [
        "Raichur Town PS", "Station Bazaar PS", "Manchalpur PS"
    ],
    "Hassan": [
        "Hassan Town PS", "Konanahalli PS", "BM Road PS"
    ],
    "Udupi": [
        "Udupi Town PS", "Malpe PS", "Brahmavar PS"
    ],
    "Vijayapura": [
        "Vijayapura Town PS", "Station Road PS", "Babaleshwar PS"
    ],
    "Chitradurga": [
        "Chitradurga Town PS", "Fort PS", "Turuvanur PS"
    ],
}

MO_TAGS = [
    "forced_entry", "blunt_weapon", "sharp_weapon", "firearm",
    "digital_fraud", "impersonation", "vehicle_used", "gang_activity",
    "night_crime", "repeat_offender", "drug_related", "domestic"
]

CASE_STATUSES = [
    "Under Investigation", "Chargesheeted", "Convicted",
    "Acquitted", "Closed", "Pending Trial"
]

NORTH_KARNATAKA = {"Kalaburagi", "Raichur", "Ballari", "Vijayapura", "Belagavi", "Hubballi-Dharwad"}
COASTAL_DISTRICTS = {"Mangaluru", "Udupi"}

# ── Utility functions ─────────────────────────────────────────────────────────

def haversine(lat1, lon1, lat2, lon2):
    """Return distance in meters between two lat/lon points."""
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def random_coord_near(lat, lon, radius_deg=0.08):
    """Generate a random coordinate near (lat, lon)."""
    return (
        round(lat + random.uniform(-radius_deg, radius_deg), 6),
        round(lon + random.uniform(-radius_deg, radius_deg), 6),
    )


def time_bucket(hour):
    if 6 <= hour < 12:
        return "Morning"
    elif 12 <= hour < 17:
        return "Afternoon"
    elif 17 <= hour < 21:
        return "Evening"
    else:
        return "Night"


def pick_mo_tags(category, hour):
    """Pick plausible MO tags for a category / time."""
    tags = []
    if category in ("Burglary",):
        if random.random() < 0.6:
            tags.append("forced_entry")
    if category in ("Assault", "Murder", "Robbery"):
        w = random.choice(["blunt_weapon", "sharp_weapon"])
        if random.random() < 0.5:
            tags.append(w)
        if category == "Murder" and random.random() < 0.15:
            tags.append("firearm")
    if category in ("Cybercrime", "Fraud"):
        tags.append("digital_fraud")
        if random.random() < 0.4:
            tags.append("impersonation")
    if category in ("Chain Snatching", "Vehicle Theft", "Robbery"):
        if random.random() < 0.5:
            tags.append("vehicle_used")
    if category in ("Robbery", "Burglary", "Murder"):
        if random.random() < 0.3:
            tags.append("gang_activity")
    if hour < 6 or hour >= 21:
        if random.random() < 0.6:
            tags.append("night_crime")
    if category == "Drug Offence":
        tags.append("drug_related")
    if category == "Domestic Violence":
        tags.append("domestic")
    return list(set(tags))  # deduplicate


def weighted_choice(items_weights):
    """Choose an item from a list of (item, weight) tuples."""
    items, weights = zip(*items_weights)
    total = sum(weights)
    r = random.uniform(0, total)
    cumulative = 0
    for item, w in zip(items, weights):
        cumulative += w
        if r <= cumulative:
            return item
    return items[-1]


def gauss_clamp(mu, sigma, lo, hi):
    return max(lo, min(hi, round(random.gauss(mu, sigma))))


# ── Step 1: Generate ~2500 incidents ──────────────────────────────────────────

def generate_incidents(n_target=2500):
    print(f"  Generating {n_target} incidents ...")

    start_date = datetime.date(2023, 1, 1)
    end_date = datetime.date(2025, 6, 30)
    total_days = (end_date - start_date).days + 1

    # District weights – Bengaluru ~40%
    district_weights = []
    for d in DISTRICTS:
        if d == "Bengaluru Urban":
            district_weights.append((d, 40))
        elif d in ("Mysuru", "Mangaluru", "Hubballi-Dharwad", "Belagavi"):
            district_weights.append((d, 7))
        else:
            district_weights.append((d, 3.3))

    # Category weights per district type
    default_cat_weights = {
        "Theft": 18, "Burglary": 10, "Robbery": 7, "Assault": 12,
        "Murder": 3, "Cybercrime": 5, "Domestic Violence": 10,
        "Drug Offence": 4, "Kidnapping": 3, "Fraud": 6,
        "Sexual Assault": 4, "Vehicle Theft": 6, "Chain Snatching": 5,
        "Property Dispute": 7,
    }

    def cat_weights_for(district):
        w = dict(default_cat_weights)
        if district == "Bengaluru Urban":
            w["Cybercrime"] = 14
            w["Vehicle Theft"] = 13
            w["Chain Snatching"] = 9
            w["Theft"] = 22
        if district in NORTH_KARNATAKA:
            w["Murder"] = 7
            w["Robbery"] = 12
            w["Property Dispute"] = 11
        if district in COASTAL_DISTRICTS:
            w["Drug Offence"] = 14
        return list(w.items())

    # Hour weights per category
    night_heavy = {h: (3 if 22 <= h or h < 5 else 1) for h in range(24)}
    day_heavy = {h: (3 if 9 <= h < 18 else 1) for h in range(24)}
    evening_heavy = {h: (3 if 17 <= h < 23 else 1) for h in range(24)}
    uniform_hour = {h: 1 for h in range(24)}

    cat_hour_profile = {
        "Robbery": night_heavy, "Burglary": night_heavy,
        "Theft": day_heavy, "Cybercrime": day_heavy, "Fraud": day_heavy,
        "Assault": evening_heavy, "Domestic Violence": evening_heavy,
        "Murder": night_heavy,
        "Chain Snatching": day_heavy, "Vehicle Theft": night_heavy,
    }

    # Severity distributions per category
    severity_params = {
        "Murder": (5, 0.3), "Robbery": (4, 0.7), "Kidnapping": (4, 0.8),
        "Sexual Assault": (4, 0.6), "Assault": (3, 0.9),
        "Drug Offence": (3, 0.8), "Burglary": (3, 0.7),
        "Domestic Violence": (3, 1.0), "Fraud": (2, 0.8),
        "Cybercrime": (2, 0.8), "Theft": (2, 0.7),
        "Vehicle Theft": (2, 0.6), "Chain Snatching": (2, 0.7),
        "Property Dispute": (2, 0.8),
    }

    # Case status weights by age-of-case
    def pick_status(days_old):
        if days_old < 90:
            return weighted_choice([
                ("Under Investigation", 50), ("Chargesheeted", 15),
                ("Pending Trial", 5), ("Closed", 10),
                ("Convicted", 2), ("Acquitted", 1),
            ])
        elif days_old < 365:
            return weighted_choice([
                ("Under Investigation", 20), ("Chargesheeted", 30),
                ("Pending Trial", 20), ("Closed", 15),
                ("Convicted", 8), ("Acquitted", 5),
            ])
        else:
            return weighted_choice([
                ("Under Investigation", 5), ("Chargesheeted", 15),
                ("Pending Trial", 15), ("Closed", 20),
                ("Convicted", 30), ("Acquitted", 15),
            ])

    # Create repeat offender suspect IDs (50-70)
    n_repeat = random.randint(50, 70)
    repeat_suspect_ids = [f"S-{1000 + i}" for i in range(n_repeat)]
    # Assign preferred district & category to each repeat offender
    repeat_profiles = {}
    for sid in repeat_suspect_ids:
        rp_district = weighted_choice(district_weights)
        rp_cats = cat_weights_for(rp_district)
        rp_category = weighted_choice(rp_cats)
        repeat_profiles[sid] = {"district": rp_district, "category": rp_category}

    # Anomaly spike definitions: (year, month, district, category, extra_count)
    anomaly_spikes = [
        (2024, 2, "Bengaluru Urban", "Theft", 45),
        (2024, 8, "Mysuru", "Assault", 35),
        (2025, 1, "Kalaburagi", "Robbery", 30),
    ]

    incidents = []
    suspect_counter = n_repeat + 1000  # unique suspects start after repeat pool
    victim_counter = 0

    # Pre-compute spike lookup
    spike_lookup = {}
    for y, m, dist, cat, extra in anomaly_spikes:
        spike_lookup[(y, m, dist, cat)] = extra

    # Generate base incidents uniformly, then add spikes
    # Decide how many base incidents
    total_spike_extra = sum(e for _, _, _, _, e in anomaly_spikes)
    n_base = n_target - total_spike_extra

    def make_incident(idx, date_obj, district, category, force_repeat_suspect=None):
        nonlocal suspect_counter, victim_counter

        center = DISTRICTS[district]
        lat, lon = random_coord_near(center["lat"], center["lon"])
        station = random.choice(STATIONS[district])

        # Hour
        hour_profile = cat_hour_profile.get(category, uniform_hour)
        hour = weighted_choice([(h, w) for h, w in hour_profile.items()])
        minute = random.randint(0, 59)
        time_str = f"{hour:02d}:{minute:02d}"

        # Severity
        sev_mu, sev_sigma = severity_params.get(category, (3, 1))
        severity = gauss_clamp(sev_mu, sev_sigma, 1, 5)

        # Suspect
        if force_repeat_suspect:
            suspect_id = force_repeat_suspect
        elif random.random() < 0.25:
            suspect_id = random.choice(repeat_suspect_ids)
        else:
            suspect_counter += 1
            suspect_id = f"S-{suspect_counter}"

        victim_counter += 1
        victim_id = f"V-{victim_counter}"

        # Demographics
        age_victim = gauss_clamp(32, 12, 5, 80)
        age_accused = gauss_clamp(30, 10, 16, 65)
        gender_victim = weighted_choice([("Male", 55), ("Female", 40), ("Other", 5)])
        gender_accused = weighted_choice([("Male", 82), ("Female", 15), ("Other", 3)])
        if category in ("Sexual Assault", "Chain Snatching"):
            gender_victim = weighted_choice([("Female", 85), ("Male", 12), ("Other", 3)])
        if category == "Domestic Violence":
            gender_victim = weighted_choice([("Female", 78), ("Male", 18), ("Other", 4)])

        days_old = (datetime.date(2025, 6, 30) - date_obj).days
        status = pick_status(days_old)

        mo = pick_mo_tags(category, hour)
        # Tag repeat offenders
        if suspect_id in repeat_profiles:
            if "repeat_offender" not in mo:
                mo.append("repeat_offender")

        tb = time_bucket(hour)

        crime_no = f"KA-{district[:3].upper()}-{date_obj.year}-{idx:05d}"

        return {
            "id": idx,
            "crimeNo": crime_no,
            "date": date_obj.isoformat(),
            "time": time_str,
            "category": category,
            "district": district,
            "station": station,
            "lat": lat,
            "lon": lon,
            "severity": severity,
            "suspectId": suspect_id,
            "victimId": victim_id,
            "moTags": mo,
            "ageVictim": age_victim,
            "ageAccused": age_accused,
            "genderVictim": gender_victim,
            "genderAccused": gender_accused,
            "caseStatus": status,
            "timeBucket": tb,
        }

    idx = 1

    # Generate base incidents
    for _ in range(n_base):
        day_offset = random.randint(0, total_days - 1)
        date_obj = start_date + datetime.timedelta(days=day_offset)

        district = weighted_choice(district_weights)
        category = weighted_choice(cat_weights_for(district))

        # Weekend spike for assault / domestic violence
        if date_obj.weekday() >= 5:  # Sat / Sun
            if random.random() < 0.35:
                category = random.choice(["Assault", "Domestic Violence"])

        incidents.append(make_incident(idx, date_obj, district, category))
        idx += 1

    # Inject anomaly spikes
    for y, m, dist, cat, extra in anomaly_spikes:
        days_in_month = (datetime.date(y, m + 1, 1) - datetime.date(y, m, 1)).days if m < 12 else 31
        for _ in range(extra):
            d = random.randint(1, days_in_month)
            date_obj = datetime.date(y, m, d)
            incidents.append(make_incident(idx, date_obj, dist, cat))
            idx += 1

    # Sort by date
    incidents.sort(key=lambda x: (x["date"], x["time"]))
    # Re-assign sequential IDs
    for i, inc in enumerate(incidents):
        inc["id"] = i + 1

    print(f"    -> {len(incidents)} incidents generated.")
    return incidents


# ── Step 2: Hotspot clustering ────────────────────────────────────────────────

def generate_hotspots(incidents, target=25):
    print("  Computing hotspots ...")

    # Group incidents by district
    by_district = defaultdict(list)
    for inc in incidents:
        by_district[inc["district"]].append(inc)

    clusters = []

    for district, incs in by_district.items():
        points = [(inc["lat"], inc["lon"], inc["category"], inc["severity"]) for inc in incs]
        used = [False] * len(points)

        for i in range(len(points)):
            if used[i]:
                continue
            clat, clon = points[i][0], points[i][1]
            members = [i]
            used[i] = True
            for j in range(i + 1, len(points)):
                if used[j]:
                    continue
                if haversine(clat, clon, points[j][0], points[j][1]) < 2000:
                    members.append(j)
                    used[j] = True
            if len(members) >= 8:
                avg_lat = sum(points[m][0] for m in members) / len(members)
                avg_lon = sum(points[m][1] for m in members) / len(members)
                cats = [points[m][2] for m in members]
                primary_cat = Counter(cats).most_common(1)[0][0]
                avg_sev = sum(points[m][3] for m in members) / len(members)
                max_dist = max(haversine(avg_lat, avg_lon, points[m][0], points[m][1]) for m in members)

                risk = "Low"
                if avg_sev >= 4:
                    risk = "Critical"
                elif avg_sev >= 3:
                    risk = "High"
                elif avg_sev >= 2.2:
                    risk = "Medium"

                clusters.append({
                    "lat": round(avg_lat, 6),
                    "lon": round(avg_lon, 6),
                    "radius": round(max_dist, 1),
                    "incidentCount": len(members),
                    "primaryCategory": primary_cat,
                    "district": district,
                    "riskLevel": risk,
                    "_severity_avg": avg_sev,
                })

    # Sort by incident count descending, take top target
    clusters.sort(key=lambda c: c["incidentCount"], reverse=True)
    clusters = clusters[:target]
    for i, c in enumerate(clusters):
        c["id"] = i + 1
        del c["_severity_avg"]

    print(f"    -> {len(clusters)} hotspots created.")
    return clusters


# ── Step 3: Trends with z-scores ─────────────────────────────────────────────

def generate_trends(incidents):
    print("  Computing monthly trends ...")

    # Monthly counts per (district, category)
    monthly = defaultdict(int)
    for inc in incidents:
        ym = inc["date"][:7]  # "2023-01"
        monthly[(ym, inc["district"], inc["category"])] += 1

    # Build sorted list of months
    all_months = sorted(set(k[0] for k in monthly))

    # For each (district, category), compute rolling z-score with 6-month window
    dc_pairs = set((k[1], k[2]) for k in monthly)

    trends = []
    for district, category in dc_pairs:
        series = [monthly.get((m, district, category), 0) for m in all_months]

        for i, month in enumerate(all_months):
            count = series[i]
            # Window: up to 6 preceding months (not including current)
            window_start = max(0, i - 6)
            window = series[window_start:i]
            if len(window) >= 3:
                mean = sum(window) / len(window)
                variance = sum((x - mean) ** 2 for x in window) / len(window)
                std = math.sqrt(variance) if variance > 0 else 1
                z = round((count - mean) / std, 2)
            else:
                z = 0.0

            trends.append({
                "month": month,
                "district": district,
                "category": category,
                "count": count,
                "zScore": z,
                "isAnomaly": abs(z) > 2,
            })

    print(f"    -> {len(trends)} trend records.")
    return trends


# ── Step 4: Network graph ────────────────────────────────────────────────────

def generate_network(incidents, max_nodes=150, max_edges=200):
    print("  Building network graph ...")

    # Count connections per suspect
    suspect_incidents = defaultdict(list)
    for inc in incidents:
        suspect_incidents[inc["suspectId"]].append(inc)

    # Top 30 most-connected suspects
    top_suspects = sorted(suspect_incidents, key=lambda s: len(suspect_incidents[s]), reverse=True)[:30]

    nodes = {}
    edges_set = {}  # (src, tgt, type) -> weight

    for sid in top_suspects:
        nodes[sid] = {
            "id": sid, "type": "suspect", "label": sid,
            "group": suspect_incidents[sid][0]["district"],
            "size": len(suspect_incidents[sid]),
        }

        for inc in suspect_incidents[sid]:
            vid = inc["victimId"]
            station = inc["station"]
            cat = inc["category"]

            # Victim node
            if vid not in nodes:
                nodes[vid] = {
                    "id": vid, "type": "victim", "label": vid,
                    "group": inc["district"], "size": 1,
                }

            # Station node
            st_id = f"ST-{station}"
            if st_id not in nodes:
                nodes[st_id] = {
                    "id": st_id, "type": "station", "label": station,
                    "group": inc["district"], "size": 2,
                }
            else:
                nodes[st_id]["size"] += 1

            # Category node
            cat_id = f"CAT-{cat}"
            if cat_id not in nodes:
                nodes[cat_id] = {
                    "id": cat_id, "type": "category", "label": cat,
                    "group": "all", "size": 3,
                }

            # Edges
            for edge_key in [
                (sid, vid, "suspect-victim"),
                (sid, st_id, "suspect-station"),
                (vid, cat_id, "victim-category"),
            ]:
                if edge_key in edges_set:
                    edges_set[edge_key] += 1
                else:
                    edges_set[edge_key] = 1

    # Trim to max_nodes
    node_list = list(nodes.values())
    if len(node_list) > max_nodes:
        # Keep all suspects & categories, trim victims by size
        suspects_cats_stations = [n for n in node_list if n["type"] in ("suspect", "category", "station")]
        victims = [n for n in node_list if n["type"] == "victim"]
        remaining = max_nodes - len(suspects_cats_stations)
        victims = victims[:max(remaining, 0)]
        node_list = suspects_cats_stations + victims

    keep_ids = {n["id"] for n in node_list}

    edge_list = []
    for (src, tgt, etype), weight in edges_set.items():
        if src in keep_ids and tgt in keep_ids:
            edge_list.append({
                "source": src, "target": tgt, "type": etype, "weight": weight,
            })

    # Trim edges
    edge_list.sort(key=lambda e: e["weight"], reverse=True)
    edge_list = edge_list[:max_edges]

    print(f"    -> {len(node_list)} nodes, {len(edge_list)} edges.")
    return {"nodes": node_list, "edges": edge_list}


# ── Step 5: Risk scores ──────────────────────────────────────────────────────

def generate_risk_scores(incidents, hotspots):
    print("  Computing district risk scores ...")

    by_district = defaultdict(list)
    for inc in incidents:
        by_district[inc["district"]].append(inc)

    # Recent = last 6 months (Jan 2025 – Jun 2025)
    recent_cutoff = "2025-01"
    older_cutoff_start = "2024-07"

    # Hotspot counts per district
    hs_count = Counter(h["district"] for h in hotspots)

    scores = []
    for district in DISTRICTS:
        incs = by_district[district]
        total = len(incs)
        avg_sev = sum(i["severity"] for i in incs) / max(total, 1)

        # Trend: compare recent 6 months vs prior 6 months
        recent = [i for i in incs if i["date"][:7] >= recent_cutoff]
        older = [i for i in incs if older_cutoff_start <= i["date"][:7] < recent_cutoff]
        recent_rate = len(recent) / 6
        older_rate = len(older) / 6 if older else recent_rate
        if recent_rate > older_rate * 1.15:
            trend_label = "increasing"
            trend_score = 1.0
        elif recent_rate < older_rate * 0.85:
            trend_label = "decreasing"
            trend_score = 0.3
        else:
            trend_label = "stable"
            trend_score = 0.6

        # Repeat offenders ratio
        suspect_counts = Counter(i["suspectId"] for i in incs)
        repeat = sum(1 for s, c in suspect_counts.items() if c > 1)
        repeat_ratio = repeat / max(len(suspect_counts), 1)

        # Top category
        top_cat = Counter(i["category"] for i in incs).most_common(1)[0][0] if incs else "N/A"

        # Composite score (0-100)
        max_total = max(len(by_district[d]) for d in DISTRICTS)
        norm_total = total / max(max_total, 1)
        norm_sev = (avg_sev - 1) / 4  # 1-5 -> 0-1
        norm_repeat = min(repeat_ratio * 3, 1.0)

        score = round(
            (norm_total * 0.4 + norm_sev * 0.2 + trend_score * 0.2 + norm_repeat * 0.2) * 100, 1
        )
        score = min(score, 100)

        scores.append({
            "district": district,
            "score": score,
            "totalIncidents": total,
            "recentTrend": trend_label,
            "topCategory": top_cat,
            "hotspotCount": hs_count.get(district, 0),
            "avgSeverity": round(avg_sev, 2),
        })

    # Rank
    scores.sort(key=lambda s: s["score"], reverse=True)
    for i, s in enumerate(scores):
        s["rank"] = i + 1

    print(f"    -> {len(scores)} district scores.")
    return scores


# ── Step 6: Summary stats ────────────────────────────────────────────────────

def generate_stats(incidents):
    print("  Computing summary stats ...")

    total = len(incidents)
    districts = set(i["district"] for i in incidents)
    stations = set(i["station"] for i in incidents)
    suspects = set(i["suspectId"] for i in incidents)
    victims = set(i["victimId"] for i in incidents)
    avg_sev = round(sum(i["severity"] for i in incidents) / total, 2)

    status_bd = dict(Counter(i["caseStatus"] for i in incidents))
    cat_bd = dict(Counter(i["category"] for i in incidents))

    monthly_totals_counter = Counter(i["date"][:7] for i in incidents)
    monthly_totals = [{"month": m, "count": c} for m, c in sorted(monthly_totals_counter.items())]

    return {
        "totalIncidents": total,
        "totalDistricts": len(districts),
        "totalStations": len(stations),
        "totalSuspects": len(suspects),
        "totalVictims": len(victims),
        "avgSeverity": avg_sev,
        "caseStatusBreakdown": status_bd,
        "categoryBreakdown": cat_bd,
        "monthlyTotals": monthly_totals,
    }


# ── Step 7: Anomaly detection ────────────────────────────────────────────────

def generate_anomalies(trends):
    print("  Detecting anomalies ...")

    anomalies = []
    aid = 1
    for t in trends:
        if t["isAnomaly"] and t["count"] > 0:
            z = t["zScore"]
            severity = "critical" if abs(z) > 3 else "warning"
            direction = "spike" if z > 0 else "drop"
            # Estimate expected count from z-score
            # expected ≈ count - z * std; approximate std from window; just report as description
            desc = (
                f"{'Unusual spike' if z > 0 else 'Unusual drop'} in {t['category']} incidents "
                f"in {t['district']} during {t['month']} "
                f"(z-score {z:+.2f})."
            )
            anomalies.append({
                "id": aid,
                "month": t["month"],
                "district": t["district"],
                "category": t["category"],
                "expectedCount": max(0, round(t["count"] - z * max(t["count"] * 0.3, 1))),
                "actualCount": t["count"],
                "zScore": z,
                "severity": severity,
                "description": desc,
            })
            aid += 1

    print(f"    -> {len(anomalies)} anomalies detected.")
    return anomalies


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Karnataka Crime Data Generator")
    print("=" * 60)

    incidents = generate_incidents(2500)
    hotspots = generate_hotspots(incidents, target=25)
    trends = generate_trends(incidents)
    network = generate_network(incidents)
    risk_scores = generate_risk_scores(incidents, hotspots)
    stats = generate_stats(incidents)
    anomalies = generate_anomalies(trends)

    output = {
        "incidents": incidents,
        "hotspots": hotspots,
        "trends": trends,
        "network": network,
        "riskScores": risk_scores,
        "stats": stats,
        "anomalies": anomalies,
    }

    out_path = "dashboard_data.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    import os
    size_bytes = os.path.getsize(out_path)
    size_mb = size_bytes / (1024 * 1024)

    print()
    print("=" * 60)
    print(f"Output: {out_path}")
    print(f"Size:   {size_bytes:,} bytes ({size_mb:.2f} MB)")
    print(f"Keys:   {list(output.keys())}")
    print(f"Incidents:   {len(incidents)}")
    print(f"Hotspots:    {len(hotspots)}")
    print(f"Trends:      {len(trends)}")
    print(f"Network:     {len(network['nodes'])} nodes, {len(network['edges'])} edges")
    print(f"Risk Scores: {len(risk_scores)}")
    print(f"Anomalies:   {len(anomalies)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
