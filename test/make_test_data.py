"""Made-up Barcelona and MIMIC-IV style files with planted signals. No real data."""
import sys
from pathlib import Path
import numpy as np, pandas as pd

out, NB, NM = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
r = np.random.default_rng(5)
H = lambda x: pd.to_timedelta(x, unit="h").round("s")
b, m = out / "barcelona", out / "mimic" / "hosp"
b.mkdir(parents=True, exist_ok=True); m.mkdir(parents=True, exist_ok=True)


def readings(hours, every):
    k = np.maximum((hours / every).astype(int), 1)
    i = np.repeat(np.arange(len(hours)), k)
    return i, r.uniform(0, 1, len(i)) * hours[i]


def drift(i, t, hours, comp, size):  # values move as the event approaches; stronger before death than ICU transfer
    return np.array([0, .6, 1.2])[comp[i]] * size * np.clip(1 - (hours[i] - t) / 36, 0, 1)


# Barcelona: 12% of events are ICU transfers
comp = r.choice([0, 1, 2], NB, p=[.93, .009, .061]); hours = r.gamma(2, 50, NB) + 3
start = pd.Timestamp("2022-01-01 06:00") + H(r.uniform(0, 8000, NB)); end = start + H(hours)
death = pd.Series(end).dt.normalize().where(comp == 2)
late = (comp == 2) & (r.random(NB) < .1); death[late] += pd.Timedelta(days=3)
pat = np.array([f"P{j}" for j in r.integers(0, int(NB * .8), NB)])
pd.DataFrame(dict(stay_id=[f"S{j}" for j in range(NB)], episode_ref=[f"E{j}" for j in range(NB)], start_date=start, end_date=end, ou_med_ref=r.choice(["ONC", "MED"], NB, p=[.2, .8]),
    to_icu=(comp == 1) * 1, hosp_mortality_bin=(comp == 2) * 1, hosp_mortality_date=death, patient_ref=pat, age_at_admission=r.integers(18, 95, NB))).to_csv(b / "ward_stays.csv", index=False)
u = np.unique(pat)
pd.DataFrame(dict(patient_ref=u, sex=r.choice(["1", "2", "*"], len(u), p=[.54, .45, .01]))).to_csv(b / "demographic.csv", index=False)
pd.DataFrame(dict(ou_med_ref=["ONC", "MED"], descr=["ONCOLOGIA", "MEDICINA"], English=["Medical oncology", "Medicine"])).to_csv(b / "ou_med_ref_dic.csv", index=False)
V = []
for code, mu, sd, size in (("FC", 80, 12, 15), ("P_ART_S", 122, 15, -14), ("P_ART_D", 70, 9, -5), ("FR", 17, 2.5, 4), ("PULSIOX", 96, 1.6, -3), ("TEMP", 36.5, .4, .3), ("NEWS_2", 2, 1, 2)):
    i, t = readings(hours, 6); V.append(pd.DataFrame(dict(i=i, t=t, result_num=np.round(mu + sd * r.normal(size=len(i)) + drift(i, t, hours, comp, size), 1), result_txt=None, rc_sap_ref=code)))
for code, vals, p in (("ESTADO_CONCIENC", ["ESTADO_CONCIENC_1", "ESTADO_CONCIENC_6"], .03), ("O2_DIS", ["O2_DIS_6", "O2_DIS_1"], .2)):
    i, t = readings(hours, 8); V.append(pd.DataFrame(dict(i=i, t=t, result_num=np.nan, result_txt=np.where(r.random(len(i)) < p, vals[1], vals[0]), rc_sap_ref=code)))
v = pd.concat(V).sample(frac=1, random_state=1)
v["stay_id"], v["result_date"] = "S" + v.i.astype(str), start[v.i] + H(v.t)
v[["stay_id", "result_date", "result_num", "result_txt", "rc_sap_ref"]].to_csv(b / "vitals.csv", index=False)
pd.DataFrame([("ESTADO_CONCIENC", "ESTADO_CONCIENC_1", "Alerta", "Alert"), ("ESTADO_CONCIENC", "ESTADO_CONCIENC_6", "Inconsciente", "Unconscious"), ("ESTADO_CONCIENC", "ESTADO_CONCIENC_7", "Otro (especificar)", "Other (specify)"), ("O2_DIS", "O2_DIS_6", "No requiere", "Not required"), ("O2_DIS", "O2_DIS_1", "Gafas nasales", "Nasal cannula"), ("O2_DIS", "O2_DIS_5", "Otro (especificar)", "Other (specify)")],
             columns=["rc_sap_ref", "result_txt", "descr", "English"]).to_csv(b / "vitals_values_dic.csv", index=False)
L = []
NAMES = (("L_WBC", 51301, 8, 3, 3), ("L_HB", 51222, 11, 1.8, -1), ("L_CR", 50912, 1.0, .35, .5), ("L_K", 50971, 4.2, .45, .3))
for code, _, mu, sd, size in NAMES:
    i, t = readings(hours, 30); t = t - 10 * (r.random(len(t)) < .1)
    L.append(pd.DataFrame(dict(i=i, t=t, lab_sap_ref=code, result_num=np.abs(mu + sd * r.normal(size=len(i)) + drift(i, t, hours, comp, size)).round(2))))
l = pd.concat(L + [L[0].assign(lab_sap_ref="L_URWBC")[:500]])
l.loc[l.lab_sap_ref.eq("L_HB"), "result_num"] *= 10
l["stay_id"], l["extract_date"], l["result_txt"] = "S" + l.i.astype(str), start[l.i] + H(l.t), ""
l[["stay_id", "lab_sap_ref", "result_num", "result_txt", "extract_date"]].to_csv(b / "labs.csv", index=False)
pd.DataFrame([("L_WBC", "Leucocits", "10^9/L", "", "Leukocytes [#/volume] in Blood"), ("L_URWBC", "Leucocits orina", "", "", "Leukocytes [#/volume] in Urine"), ("L_HB", "Hemoglobina", "g/dL", "", "Hemoglobin [Mass/volume] in Blood"),
              ("L_A1C", "Hemoglobina glicada", "%", "", "Hemoglobin A1c"), ("L_CR", "Creatinina", "mg/dL", "", "Creatinine [Mass/volume] in Serum"), ("L_K", "Potassi", "mmol/L", "", "Potassium [Moles/volume] in Serum")],
             columns=["lab_sap_ref", "lab_descr", "units", "loinc_code", "loinc_name"]).to_csv(b / "laboratory_dic.csv", index=False)

# MIMIC-IV: 84% of events are ICU transfers
comp = r.choice([0, 1, 2], NM, p=[.945, .046, .009]); hours = r.gamma(2, 40, NM) + 3
sub = np.sort(r.integers(0, int(NM * .45), NM)) + 10_000_000; hadm = np.arange(NM) + 20_000_000
start = pd.Timestamp("2130-01-01") + H(r.uniform(0, 4e5, NM)); end = start + H(hours); mid = start + H(hours * .4)
row = lambda e, c, a, z, k=slice(None): pd.DataFrame(dict(subject_id=sub, hadm_id=hadm, eventtype=e, careunit=c, intime=a, outtime=z))[k]
w = r.choice(["Medicine", "Med/Surg", "Surgery/Trauma", "Oncology"], NM)
t = pd.concat([row("ED", "Emergency Department", start - H(5), start), row("admit", w, start, mid), row("transfer", w, mid, end),
               row("transfer", r.choice(["Medical Intensive Care Unit (MICU)", "Cardiac Vascular Intensive Care Unit (CVICU)"], NM, p=[.8, .2]), end, end + H(30), comp == 1), row("discharge", None, end + H(31), pd.NaT)])
t.insert(2, "transfer_id", np.arange(len(t))); t.to_csv(m / "transfers.csv", index=False)
pd.DataFrame(dict(subject_id=sub, hadm_id=hadm, admittime=start - H(5), hospital_expire_flag=(comp == 2) * 1)).to_csv(m / "admissions.csv", index=False)
u = np.unique(sub); pd.DataFrame(dict(subject_id=u, gender=r.choice(["M", "F"], len(u)), anchor_age=r.integers(18, 90, len(u)), anchor_year=2140)).to_csv(m / "patients.csv", index=False)
L = []
for _, item, mu, sd, size in NAMES:
    i, t = readings(hours, 22); t = t - 10 * (r.random(len(t)) < .1)
    L.append(pd.DataFrame(dict(subject_id=sub[i], itemid=item, charttime=start[i] + H(t), valuenum=np.abs(mu + sd * r.normal(size=len(i)) + drift(i, t, hours, comp, size)).round(2))))
pd.concat(L + [L[0].assign(itemid=99999)]).sort_values("subject_id").to_csv(m / "labevents.csv", index=False)
lim = r.random(NM) < np.array([.05, .08, .7])[comp]; pid = [f"{j}-1" for j in range(NM)]
pd.DataFrame(dict(poe_id=pid, subject_id=sub, hadm_id=hadm, ordertime=start + H(hours * .5))).to_csv(m / "poe.csv", index=False)
pd.DataFrame(dict(poe_id=pid, field_name="Code status", field_value=np.where(lim, "DNAR (Do Not Attempt Resuscitation)", "Resuscitate (Full code)"))).to_csv(m / "poe_detail.csv", index=False)
print("made", NB, NM)
