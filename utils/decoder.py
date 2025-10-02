import json
import polyline
import sys
from pathlib import Path

# настройка путей
HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent
DATA_DIR = PROJECT_ROOT / "data"
ROUTES_FILE = DATA_DIR / "routes.json"

# проверка что папка существует
DATA_DIR.mkdir(parents=True, exist_ok=True)

# отладка - выводим cwd и пути
print("cwd:", Path.cwd())
print("__file__:", Path(__file__).resolve())
print("PROJECT_ROOT:", PROJECT_ROOT)
print("ROUTES_FILE:", ROUTES_FILE)
print("ROUTES_FILE.exists():", ROUTES_FILE.exists())

# преобразуем предварительную полилинию в координаты точек

polyline_str = "atjlJwtaxD?lB?PCPAPsA@CmFAeBA{BC}FAmGCgEAsD?_@?WAcFAwA?U?WCyEA_EAoEAmAAwC?gBrTa@n@ClFKHAN?rDKzCERApDG|BE|@CvBGr@I\\?Am@KuH?oDCyGCoFEaREiGMqI?eAK{EE}ASyG?OAi@k@oMa@kJ]sGSyDi@}JMuBs@oMUeDm@yJi@{IK_BEi@QiDQkCs@iKk@oIOgBk@uGQuBGm@SyBO}AA?MuAo@iGe@}D}@sIMeAMcAE_@}BcPgAeIo@{DcAaIIm@q@sEO}@a@_CG]Ii@c@yBaBkJBeACw@Gi@w@gEoA}Gw@wEwAuHo@}CQu@EKEGQKICKAm@aDUiAi@kCaAyEy@{DOu@qBmJs@oDwAmH}@cEi@_Cy@oDuA}Go@yCOo@o@mCYeAo@gBo@gCKe@IWIWOo@qAkFKa@[qAqAkFEMS{@Sy@Mk@EOS{@Sy@Mk@{AiGOm@w@_DS{@AGQq@}@qDwBaJU{@Uy@UaAGU]yAI]I_@IYS{@CKOo@wBcJSy@Me@Q{@S{@GWKe@]cBg@_CcB{HiAyFWkAgCuLcCcLoB_J}AeKUwAOuAKw@_@cCgAkGCM_@_CO_AOaAoA_IO}@?AO_A_@_CO_AO_AO_AQaA_@_CO_AeA_Hi@qD[gBEYHiCYeBIk@mA{H[sBq@iE]_CQmA_@cC_@yBo@eEi@cDKOMS[c@_@aC_@eCMq@e@qCm@{Dc@oC_@gCc@_DWmBc@qDe@eEi@}Ea@sDOiB}AyRe@uGc@qHe@uJKeBGwA?}@YiIGuAI_BU_EMeCE}@_@yGCWMkCGeAAAGmAScDMyBm@eJK}AUyCAUO}AIe@EMGUOaAqBgNq@aE]cCEWEUCQm@{DiAkHw@wEuA{Iu@_F_@_CQiAk@mDkH_e@EUMw@GYqA}HWcBSgB[uBYeBKq@Ik@OgAOiAKy@Ku@M{AIeAW{CCYC_@IeAQoDKeDGmCAoAAkAAmB?cA@wA?u@BoB@k@DkCFyBf@mO\\cKJqB@c@B}@?Kp@mRR_GBs@RkF^uKBa@B{@NkEFsAbAmY`@iKXqI?EpA}]DgAxDyeAf@mNJmCbBsd@B{@DgANsE`@yMNuELcGL{FDuABiAJ}EDaDJgJFsJHgL@sD?kF?oN?cEAgA?m@EyIAkBCoCEuEAgAKkJGsFIsEKuEGaDGoCGsCCsACy@GyBGgB?OCu@IyCKyCMsDCcAE}@I_BCw@OoDUqFUgFQiDS}Da@eH[}EMwBI}@G{@mAcQAGe@eGa@qEWyCs@_Ia@qEUkCs@kHAIoBuSgDg]_A}JyAoOcAcLUeCE_@e@uF_@sEo@yHW{CM}Ac@yFAEG}@SiCO}BUuC[iEm@aJG{@Gy@_BuVGeAKkB[aG[cGyAkWo@mLQiD_AyRc@}J]uFSmG_@oHw@cT]mJC{@Cy@KwCYcKUiHKqEKiDMwFEkBQmGMcGW}MKiIGqBAaAWqQQ}MAkAOqLKqKIuHCgAAcAA}@GcOCqIGu[CkKA{FCmDCoEC{@CwBOgHQkHEqAI}BGkBCa@QeEYcGGeAk@mLeAuScAgSoAiVKoBEeAGeAGeAc@_JMkCGeAAWg@mKGeAQyDAYq@kNc@qIU_Fi@}KMqCEoAe@gLa@qKi@sL[wGOuC]eH[_Ha@{HmAgVo@_NM{BGiAYsFq@mMm@yMwB{b@_Cce@IiBo@sMsFuiAOoCEaAsGorAaAwRu@wLm@gMu@aQMsCOcEGsBUgQIoGEmDAeAAgAAc@IaIEoCM{LGoGAgAAi@?[MuKMeKEoEAeACgBG}FEoDUoPIoGWqQOqKOqKQaOMiLCyAImHKwHG}GCuEAeBAyG@oLDwFJsJR{IZcKBu@\\cI\\sGZmFJwAvCm]NaBXyCv@sHVsCd@sDpAaNBWJaAHu@@MBQ@SJcAn@mGDYDi@XgCZ_DjC}Vz@sIv@qHnAcM?AJaAj@{FNuAhAuKVkCLyAXiDVaDHaALaBH{AVaFLuCLcDFyBFeBDmBBsA@g@@y@@K?gA@g@?_@@e@?a@?gA@gA?eA?o@@kCAwDAyCCwBEqEIaFQiLUuMO_KEkCAe@CgBScJQyNMqHOuJEqFIsEEkCCeAQgLAKQkLAs@ASAq@EmCYqPAeAA_@Ak@EkBG}BEiBEiDIeFCoBE_EEcBCcBEcDFoDFcAFo@Jk@Vy@^k@TURQZIf@@^BRFTFl@jAPr@Fl@D^Bb@B~@Av@Cp@Gt@Gh@Ib@MZO`@SZMPg@f@aDZc@FQ@WBOBSBc@HqCTqA\\e@^e@t@Wp@]`B]nQCbACz@OdCSjASt@Q^[b@k@l@gAn@qA`AoFjE}BxBWTkAj@WFy@RoCb@wCZyCA}BWcCm@qFkBc@Oa@O_A[kCcBaEcEuDsDuAuAyByBm@o@iEiEyGmGeD_DyHkHqAiAoAgAw@c@c@Yg@Uq@Qm@OeAUk@OiCa@aAW]MYSQUIQKUIYMi@Kq@Kw@E{AAcBAqAAsB?[GsOAcEAkC?kA?iA@cA@i@H{DFaCBuBA}@EcBEg@Gu@O}Bg@uEKw@]uBcAqGe@sCCEAE?CCECEw@mAkAuAEEEECGEIEMGYKg@u@cE_BaIG[_@gB[yB_@aD_@XUPWRMAIEGKMe@Kk@c@cCc@uBWgA?AWy@m@sA[w@[s@oB{Ec@yACIa@wAc@aBg@cBs@e@yLkI_B_AkAw@_BoAkCoB`AuGVeBv@wGdAaJt@cGfAv@PL"

try:
    coords = polyline.decode(polyline_str)
except Exception as e:
    print("Ошибка при декодировании полилинии", e)
    sys.exit(1)

# выводим список из кортежей
print(coords)

# преобразуем в формат читаемый в json

points = [{"lat": lat, "lon": lon} for (lat, lon) in coords]

route = {
    "route_id": 1,
    "address_id": [19225, 19226],
    "points": points
}

# with open("data/routes.json", "w", encoding="utf-8") as f:
#     json.dump([route], f, indent=2, ensure_ascii=False)

# записываем - если файл уже есть и в нём список - добавляем,
# иначе создаём новые список

if ROUTES_FILE.exists():
    try:
        existing = json.loads(ROUTES_FILE.read_text(encoding="utf-8"))
        if isinstance(existing, list):
            existing.append(route)
        else:
            # если в файле не список — создаём список из старого содержимого и нового маршрута
            existing = [existing, route]
    except Exception:
        existing = [route]
else:
    existing = [route]

ROUTES_FILE.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Записано {len(points)} точек в {ROUTES_FILE}")
