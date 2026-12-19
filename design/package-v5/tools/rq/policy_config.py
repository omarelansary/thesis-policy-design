#!/usr/bin/env python3
"""policy_config: route-level deployment configuration (WS3, RQ programme, AUTH-078; contract version 1, section 3 of PROGRAMME-2026-12-13.md).

    deployment_config(route, model, exposure_variant="h_like", control_variant="off") -> dict

route keys: r (cached-read price / fresh input price), write_premium (cache-write price / fresh input price; default 1.0), output_weight (output price /
fresh input price; default 4.0, flagged when missing), cache_warm_expected (bool; default False = cold, the conservative reading).
Returns {"layout": "message"|"array", "exposure": "none"|<exposure_variant>, "control": <control_variant>, "control_params": {}, "exposure_params": {}, "why": str, ...}.

WHAT THE RULE DECIDES: the layout (message = wrapper calling as arm A1; array = native calling with array append as arm TA) and whether to turn initial
exposure on (arm H). It does not choose the control variant (WS1) or the exposure variant (WS2): their names are parameters and are passed through
(control is returned as given; "off" by default). The menu is {A1, TA, H}. H with the array layout has no data and is not in the menu (untested).

THE RULE (deterministic; standard library only): bill = F + r*C + (p-1)*W + w*O over the stored Stage C task-passes (57 dev tasks x 2 passes, the two Stage C
models), cache warm or cold as the route expects. For each candidate X in {TA, H} the ratio X/A1 is computed on two estimands (aggregate, runaways included;
never-capped tasks) with a scenario-clustered bootstrap (B=2000, fixed seed 7, the draw procedure of ws3_map.py, so the rule reproduces the map; one draw shared by every contrast). X "qualifies" only if
  (1) its accuracy is not flagged for this model (gpt-oss TA: lost accuracy in both passes; the flag is stored with the evidence),
  (2) the ratio is resolved below 1 on at least one estimand (95% interval upper bound below 1 AND distance from 1 larger than the larger pass-to-pass bill
      spread S of the two arms, the Stage C closure's reading rule), and
  (3) the point ratio is below 1 on both estimands.
If none qualifies, the default A1 is returned. If both qualify, H is returned unless TA beats H on both estimands and resolves it on one. An unknown model
gets the conservative default: each Stage C model decides, and a candidate is returned only if both models return the same configuration.
mode="point" drops condition (2): a candidate qualifies when its accuracy is not flagged and its point ratio is below 1 on both estimands (TA beats H when
the point ratio H/TA is above 1 on both). Out of fold the "point" mode loses less than "resolved" against always-H (README section 5); "resolved" is the default
because it keeps the default A1 unless the evidence resolves a saving (the owner or lead may switch the default).
This is development evidence (in-sample, designer-seen, 19 scenario clusters: intervals are unreliable at this size); a result near an interval edge can flip
with the seed. The rule is not an accuracy-margin decision; configurations are chosen only on cost, and accuracy appears as a flag.
"""
import json
import random

LAYOUT_MESSAGE, LAYOUT_ARRAY = "message", "array"
_B = 2000
_SEED = 7
_MODEL_ALIASES = (("deepseek", "dsflash"), ("gpt-oss", "gptoss"), ("gptoss", "gptoss"), ("gpt_oss", "gptoss"), ("dsflash", "dsflash"))
_GRID_LIMITS = {"r": (0.02, 1.0), "write_premium": (1.0, 2.0), "output_weight": (1.0, 8.0)}

# BEGIN GENERATED DATA (build_policy_table.py)
_DATA_JSON = '{"note":"development evidence from the 57 Stage C dev tasks x 2 passes (ws3_map.py); components [F, C, W, O] per scenario and arm","models":{"dsflash":{"tables":{"aggregate":{"scenarios":["0d8a4ee","23cf851","37a8675","383cbac","396c5a2","3ab5b8b","4ec8de5","4fab96f","50e1ac9","530b157","57c3486","6171bbc","68ee2c9","6bdbc26","6c2c621","b119b1f","d4e9306","df61dc5","fac291d"],"a1|warm":[[398439,3654720,290422,123174],[80615,340416,53315,9969],[351857,7248192,299381,499016],[95621,400384,69053,26011],[101216,487104,74902,8461],[131880,536768,74994,39883],[205050,1030656,155143,75981],[209577,4848832,161679,334687],[171034,883520,138587,56658],[67415,703552,60564,11936],[279734,730048,124414,95135],[213335,819456,141140,33751],[256316,1874176,211651,221497],[27088,299200,18533,4714],[357132,1265728,287505,129254],[31303,470848,20945,11938],[56683,538944,48448,34678],[196633,4553920,131662,168011],[87345,468224,63816,48988]],"a1|cold":[[421223,3631936,313142,123174],[103335,317696,76035,9969],[374577,7225472,322101,499016],[125125,370880,98493,26011],[124000,464320,90902,8461],[154600,514048,97714,39883],[217658,1018048,167751,75981],[232297,4826112,184399,334687],[197082,857472,164635,56658],[90199,680768,83284,11936],[291510,718272,136190,95135],[231191,801600,158932,33751],[285884,1844608,241219,221497],[49808,276480,41253,4714],[375116,1247744,305489,129254],[60871,441280,50513,11938],[86251,509376,78016,34678],[222681,4527872,157710,168011],[116849,438720,93320,48988]],"ta|warm":[[483503,588608,221954,29933],[124433,295232,77404,10724],[518191,2434944,377473,121548],[180143,310912,120671,20001],[129180,428480,94367,7008],[250519,369792,116466,46528],[231419,533120,162628,59248],[321834,2707392,243509,121044],[207834,474240,118857,45804],[270689,366272,144338,9954],[550206,458304,153295,93880],[409515,530496,175548,31469],[549169,1319808,311029,218440],[103025,206720,65106,4288],[602489,861632,276185,127814],[82617,469440,50144,11000],[127007,195136,67534,26583],[288098,734528,171910,62000],[124052,272768,74376,42047]],"ta|cold":[[513071,559040,251522,29933],[147153,272512,94236,10724],[537583,2415552,396865,121548],[194479,296576,135007,20001],[158748,398912,123935,7008],[280087,340224,133234,46528],[240635,523904,171780,59248],[341226,2688000,262901,121044],[230554,451520,141577,45804],[286689,350272,160338,9954],[566206,442304,169295,93880],[439083,500928,205052,31469],[558385,1310592,320245,218440],[122417,187328,84498,4288],[625209,838912,298905,127814],[102009,450048,69536,11000],[136223,185920,76750,26583],[310818,711808,194630,62000],[146772,250048,94152,42047]],"h|warm":[[126103,464320,92718,26439],[71246,279872,49828,10996],[172384,2014336,146983,47655],[217233,1794880,180517,92863],[77090,372160,65170,8729],[164825,615680,110950,59559],[201833,630912,118190,55017],[393441,4816768,325987,159804],[225159,692096,147432,37701],[91636,402432,61396,12785],[230458,504768,147357,85395],[148352,515200,106870,30358],[420537,1154240,313159,217826],[42842,176832,26960,4095],[344004,1216192,231640,121985],[78913,453376,50217,12959],[97703,317312,57734,29051],[173761,532672,86375,48673],[94681,278080,53426,43625]],"h|cold":[[194647,395776,115182,26439],[136014,215104,68260,10996],[226720,1960000,154983,47655],[277969,1734144,195173,92863],[142754,306496,84626,8729],[222105,558400,122022,59559],[270185,562560,140334,55017],[450977,4759232,337315,159804],[285511,631744,161448,37701],[150644,343424,74068,12785],[290490,444736,160797,85395],[207616,455936,119798,30358],[474425,1100352,320711,217826],[101722,117952,39248,4095],[400772,1159424,242200,121985],[131393,400896,56361,12959],[155815,259200,69254,29051],[234433,472000,100839,48673],[151833,220928,74098,43625]]},"never_capped":{"scenarios":["0d8a4ee","23cf851","383cbac","396c5a2","3ab5b8b","4ec8de5","50e1ac9","530b157","57c3486","6171bbc","68ee2c9","6bdbc26","6c2c621","b119b1f","d4e9306","df61dc5","fac291d"],"a1|warm":[[100765,236416,76869,9840],[59075,222272,35733,6453],[61316,256000,38955,18556],[101216,487104,74902,8461],[131880,536768,74994,39883],[205050,1030656,155143,75981],[171034,883520,138587,56658],[67415,703552,60564,11936],[279734,730048,124414,95135],[213335,819456,141140,33751],[256316,1874176,211651,221497],[27088,299200,18533,4714],[357132,1265728,287505,129254],[31303,470848,20945,11938],[56683,538944,48448,34678],[87828,336896,52281,26100],[87345,468224,63816,48988]],"a1|cold":[[107229,229952,83269,9840],[72003,209344,48661,6453],[80964,236352,58539,18556],[124000,464320,90902,8461],[154600,514048,97714,39883],[217658,1018048,167751,75981],[197082,857472,164635,56658],[90199,680768,83284,11936],[291510,718272,136190,95135],[231191,801600,158932,33751],[285884,1844608,241219,221497],[49808,276480,41253,4714],[375116,1247744,305489,129254],[60871,441280,50513,11938],[86251,509376,78016,34678],[94292,330432,58745,26100],[116849,438720,93320,48988]],"ta|warm":[[143547,263680,98477,9868],[87508,202944,48805,7581],[124805,215296,82790,13278],[129180,428480,94367,7008],[250519,369792,116466,46528],[231419,533120,162628,59248],[207834,474240,118857,45804],[270689,366272,144338,9954],[550206,458304,153295,93880],[409515,530496,175548,31469],[549169,1319808,311029,218440],[103025,206720,65106,4288],[602489,861632,276185,127814],[82617,469440,50144,11000],[127007,195136,67534,26583],[151991,205312,72012,25403],[124052,272768,74376,42047]],"ta|cold":[[153403,253824,108333,9868],[100436,190016,58533,7581],[136069,204032,94054,13278],[158748,398912,123935,7008],[280087,340224,133234,46528],[240635,523904,171780,59248],[230554,451520,141577,45804],[286689,350272,160338,9954],[566206,442304,169295,93880],[439083,500928,205052,31469],[558385,1310592,320245,218440],[122417,187328,84498,4288],[625209,838912,298905,127814],[102009,450048,69536,11000],[136223,185920,76750,26583],[158455,198848,78476,25403],[146772,250048,94152,42047]],"h|warm":[[55582,184128,40969,12191],[51422,180800,34259,7124],[99220,262464,76482,32966],[77090,372160,65170,8729],[164825,615680,110950,59559],[201833,630912,118190,55017],[225159,692096,147432,37701],[91636,402432,61396,12785],[230458,504768,147357,85395],[148352,515200,106870,30358],[420537,1154240,313159,217826],[42842,176832,26960,4095],[344004,1216192,231640,121985],[78913,453376,50217,12959],[97703,317312,57734,29051],[74861,171136,25406,22979],[94681,278080,53426,43625]],"h|cold":[[81950,157760,51977,12191],[92830,139392,44819,7124],[134996,226688,81538,32966],[142754,306496,84626,8729],[222105,558400,122022,59559],[270185,562560,140334,55017],[285511,631744,161448,37701],[150644,343424,74068,12785],[290490,444736,160797,85395],[207616,455936,119798,30358],[474425,1100352,320711,217826],[101722,117952,39248,4095],[400772,1159424,242200,121985],[131393,400896,56361,12959],[155815,259200,69254,29051],[93805,152192,28990,22979],[151833,220928,74098,43625]]}},"accuracy_flag":{"ta":false,"h":false}},"gptoss":{"tables":{"aggregate":{"scenarios":["0d8a4ee","23cf851","37a8675","383cbac","396c5a2","3ab5b8b","4ec8de5","4fab96f","50e1ac9","530b157","57c3486","6171bbc","68ee2c9","6bdbc26","6c2c621","b119b1f","d4e9306","df61dc5","fac291d"],"a1|warm":[[99773,951104,62824,19295],[89940,718976,61937,14504],[111053,1257120,81008,25305],[150470,1102032,104992,26446],[50137,336624,38891,5621],[112533,3110416,93153,41368],[134167,2071200,98656,26706],[134390,1363648,97104,27494],[118824,2583072,108576,28014],[73880,1164064,71518,20153],[166956,3996832,162235,44228],[89714,2772896,86384,21034],[220469,2368208,206560,40392],[35242,294176,33776,5773],[131266,3498000,126192,51502],[59335,605840,42576,13633],[134641,1881232,108786,33040],[138973,2532384,117940,35581],[113118,1001792,98320,56233]],"a1|cold":[[102381,948496,65432,19295],[104148,704768,76145,14504],[122125,1246048,92080,25305],[155254,1097248,109776,26446],[53529,333232,42283,5621],[115893,3107056,96513,41368],[140615,2064752,105104,26706],[148646,1349392,111360,27494],[133080,2568816,122832,28014],[81832,1156112,79470,20153],[174380,3989408,169659,44228],[96930,2765680,93600,21034],[223877,2364800,209968,40392],[42426,286992,40960,5773],[142386,3486880,137312,51502],[66327,598848,49568,13633],[141985,1873888,116130,33040],[153181,2518176,132148,35581],[121022,993888,106224,56233]],"ta|warm":[[147871,739280,85548,19065],[171120,425568,90144,15130],[206984,522160,102430,19072],[191717,525968,86000,18756],[105222,287840,50624,6354],[141739,1652720,88946,25455],[227538,865232,149552,16019],[278673,1877760,199692,34990],[263771,2070016,132864,23021],[324885,1087744,186784,37509],[187889,3654768,141863,41225],[343035,3018528,229155,25368],[223532,458880,115336,15279],[90294,266480,48096,7259],[246194,3913008,189628,71532],[111182,508608,53088,13550],[134845,1683712,104176,30521],[244602,3681008,170045,58357],[261479,656384,94945,37269]],"ta|cold":[[152671,734480,90284,19065],[175904,420784,94848,15130],[213448,515696,104990,19072],[196517,521168,90704,18756],[109286,283776,53920,6354],[148955,1645504,93298,25455],[234754,858016,152848,16019],[289777,1866656,204396,34990],[267339,2066448,136400,23021],[338485,1074144,190112,37509],[208369,3634288,146727,41225],[347819,3013744,233139,25368],[227596,454816,119352,15279],[100614,256160,51632,7259],[262194,3897008,192924,71532],[122238,497552,60960,13550],[145421,1673136,107856,30521],[248010,3677600,173453,58357],[270311,647552,97473,37269]],"h|warm":[[84122,965184,76489,24308],[67556,277888,42454,10225],[83775,737056,60188,21058],[144619,528032,90576,22662],[39545,317056,37373,7243],[103460,2439456,84961,36896],[149476,2078960,100832,32066],[131305,1531744,107712,36416],[132655,3653712,116657,32850],[71426,494224,56003,14530],[116890,3325680,105997,38116],[125847,3191616,103960,25652],[107400,2122880,90130,44039],[45114,177712,28977,4871],[163847,4083408,157807,62913],[43719,457808,40928,11734],[74074,1738016,71275,30789],[176181,2932912,155389,63830],[68845,467072,60027,28825]],"h|cold":[[130298,919008,78697,24308],[114292,231152,45046,10225],[122463,698368,62028,21058],[187659,484992,92480,22662],[85657,270944,39517,7243],[149252,2393664,86785,36896],[195076,2033360,102400,32066],[177801,1485248,110176,36416],[178735,3607632,118705,32850],[117346,448304,57955,14530],[156858,3285712,108733,38116],[164519,3152944,105688,25652],[152312,2077968,91010,44039],[76650,146176,30209,4871],[210231,4037024,160031,62913],[89767,411760,42976,11734],[125226,1686864,78011,30789],[222581,2886512,157757,63830],[108989,426928,62779,28825]]},"never_capped":{"scenarios":["0d8a4ee","23cf851","37a8675","383cbac","396c5a2","4ec8de5","4fab96f","530b157","6171bbc","6bdbc26","b119b1f","d4e9306","fac291d"],"a1|warm":[[99773,951104,62824,19295],[89940,718976,61937,14504],[111053,1257120,81008,25305],[150470,1102032,104992,26446],[50137,336624,38891,5621],[76502,1247984,58288,17453],[75404,883232,51536,15923],[73880,1164064,71518,20153],[27118,852256,26144,7600],[35242,294176,33776,5773],[59335,605840,42576,13633],[134641,1881232,108786,33040],[113118,1001792,98320,56233]],"a1|cold":[[102381,948496,65432,19295],[104148,704768,76145,14504],[122125,1246048,92080,25305],[155254,1097248,109776,26446],[53529,333232,42283,5621],[81366,1243120,63152,17453],[84908,873728,61040,15923],[81832,1156112,79470,20153],[31870,847504,30896,7600],[42426,286992,40960,5773],[66327,598848,49568,13633],[141985,1873888,116130,33040],[121022,993888,106224,56233]],"ta|warm":[[147871,739280,85548,19065],[171120,425568,90144,15130],[206984,522160,102430,19072],[191717,525968,86000,18756],[105222,287840,50624,6354],[160636,377392,100304,10200],[203803,1052192,151936,24571],[324885,1087744,186784,37509],[65764,517856,24864,7522],[90294,266480,48096,7259],[111182,508608,53088,13550],[134845,1683712,104176,30521],[261479,656384,94945,37269]],"ta|cold":[[152671,734480,90284,19065],[175904,420784,94848,15130],[213448,515696,104990,19072],[196517,521168,90704,18756],[109286,283776,53920,6354],[166972,371056,102736,10200],[210155,1045840,155072,24571],[338485,1074144,190112,37509],[67348,516272,25696,7522],[100614,256160,51632,7259],[122238,497552,60960,13550],[145421,1673136,107856,30521],[270311,647552,97473,37269]],"h|warm":[[84122,965184,76489,24308],[67556,277888,42454,10225],[83775,737056,60188,21058],[144619,528032,90576,22662],[39545,317056,37373,7243],[95248,1290624,59136,19624],[89972,1179808,78272,26445],[71426,494224,56003,14530],[43708,1087824,32000,9305],[45114,177712,28977,4871],[43719,457808,40928,11734],[74074,1738016,71275,30789],[68845,467072,60027,28825]],"h|cold":[[130298,919008,78697,24308],[114292,231152,45046,10225],[122463,698368,62028,21058],[187659,484992,92480,22662],[85657,270944,39517,7243],[125776,1260096,60288,19624],[120884,1148896,79840,26445],[117346,448304,57955,14530],[58972,1072560,32608,9305],[76650,146176,30209,4871],[89767,411760,42976,11734],[125226,1686864,78011,30789],[108989,426928,62779,28825]]}},"accuracy_flag":{"ta":true,"h":false}}},"spass":{"dsflash":{"a1":0.141,"ta":0.011,"h":0.171},"gptoss":{"a1":0.115,"ta":0.162,"h":0.015}}}'
# END GENERATED DATA

_DATA = json.loads(_DATA_JSON)


def _model_key(model):
    m = str(model).lower()
    for needle, key in _MODEL_ALIASES:
        if needle in m:
            return key
    return None


def _bill(v, r, p, w):
    return v[0] + r * v[1] + (p - 1.0) * v[2] + w * v[3]


def _draws(k, b, rnd):
    out = []
    for _ in range(b):
        cnt = [0] * k
        for _ in range(k):
            cnt[rnd.randrange(k)] += 1
        out.append(cnt)
    return out


def _ratios(table, cache, r, p, w, b=_B, seed=_SEED):
    """{"ta/a1": (pt, lo, hi), "h/a1": ..., "h/ta": ...} from one estimand's per-scenario component table
    table = {"scenarios": [...], "a1|warm": [[F,C,W,O] per scenario], ...}."""
    k = len(table["scenarios"])
    cnts = _draws(k, b, random.Random(seed))
    tot = {}
    boot = {}
    for a in ("a1", "ta", "h"):
        rows = table[a + "|" + cache]
        tot[a] = [sum(row[j] for row in rows) for j in range(4)]
        boot[a] = [[sum(cn[i] * rows[i][j] for i in range(k)) for j in range(4)] for cn in cnts]
    out = {}
    for name, (x, y) in (("ta/a1", ("ta", "a1")), ("h/a1", ("h", "a1")), ("h/ta", ("h", "ta"))):
        den = _bill(tot[y], r, p, w)
        pt = _bill(tot[x], r, p, w) / den if den else float("nan")
        vals = sorted(_bill(bx, r, p, w) / _bill(by, r, p, w) for bx, by in zip(boot[x], boot[y]) if _bill(by, r, p, w))
        out[name] = (pt, vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1])
    return out


def decide(tables, flags, spass, route_r, route_p, route_w, cache, b=_B, seed=_SEED, mode="resolved"):
    """Core rule on one model's evidence. tables: {"aggregate": table, "never_capped": table}; flags: {"ta": bool, "h": bool} (True = accuracy flagged);
    spass: {"a1": S, "ta": S, "h": S}. Returns (choice in {"a1","ta","h"}, notes list, evidence dict)."""
    rat = {est: _ratios(tables[est], cache, route_r, route_p, route_w, b, seed) for est in ("aggregate", "never_capped")}
    notes = []
    ok = {}
    for c in ("ta", "h"):
        s = max(spass[c], spass["a1"])
        res = {est: (rat[est][c + "/a1"][2] < 1.0 and 1.0 - rat[est][c + "/a1"][0] > s) for est in rat}
        pts = all(rat[est][c + "/a1"][0] < 1.0 for est in rat)
        cost_ok = pts if mode == "point" else (any(res.values()) and pts)
        if cost_ok and flags.get(c):
            notes.append(c.upper() + " is cheaper but accuracy-flagged for this model: not chosen")
        elif cost_ok:
            ok[c] = True
        elif mode != "point" and any(res.values()) and not pts:
            notes.append(c.upper() + " resolved cheaper on one estimand but not below 1 on the other: not chosen")
    if not ok:
        return "a1", notes, rat
    if len(ok) == 2:
        s = max(spass["ta"], spass["h"])
        ta_wins = all(rat[est]["h/ta"][0] > 1.0 for est in rat) and (mode == "point" or any(rat[est]["h/ta"][1] > 1.0 and rat[est]["h/ta"][0] - 1.0 > s for est in rat))
        return ("ta" if ta_wins else "h"), notes, rat
    return next(iter(ok)), notes, rat


def _config(choice, exposure_variant, control_variant, why, extra):
    layout = LAYOUT_ARRAY if choice == "ta" else LAYOUT_MESSAGE
    out = {"layout": layout, "exposure": exposure_variant if choice == "h" else "none", "control": control_variant, "control_params": {}, "exposure_params": {}, "why": why,
           "arm_equivalent": {"a1": "A1 (message layout, wrapper calling, no exposure)", "ta": "TA (array layout, native calling)", "h": "H-like (message layout, wrapper calling, initial exposure)"}[choice],
           "evidence_class": "development (in-sample, designer-seen); not validated on held-out tasks"}
    out.update(extra)
    return out


# ---- Policy v0 (lead's integration decision, 2026-12-13; inputs/rq/POLICY-V0-2026-12-13.md). Development evidence only.
# WS3: always-H (message layout plus initial exposure) is the best fixed configuration over the condition grid on both models and choosing by
# condition did not beat it out of fold, so v0 does not switch layout; WS2: exposure = the model predictor as run in Stage C ("model");
# WS1: control "guard-safe" on DeepSeek, "off" on gpt-oss (no safe rule). Unknown models: exposure on, control off (thresholds do not transfer).
V0_CONTROL = {"deepseek": "guard-safe", "gpt-oss": "off"}


def _v0(model, force_control=None):
    mk = (model or "").lower()
    fam = "deepseek" if "deepseek" in mk else ("gpt-oss" if "gpt-oss" in mk else None)
    ctl = force_control or (V0_CONTROL[fam] if fam else "off")
    why = ("policy v0 (POLICY-V0-2026-12-13): message layout, exposure = model predictor, control = %s for %s%s"
           % (ctl, fam or "an unknown model", " (forced: ablation check of the per-model control choice)" if force_control else ""))
    return {"layout": LAYOUT_MESSAGE, "exposure": "model", "control": ctl, "exposure_params": {"variant": "model"},
            "control_params": ({"variant": ctl} if ctl != "off" else {}), "why": why, "mode": "v0" if not force_control else "v0_forcectl",
            "evidence_class": "development (in-sample, designer-seen); not validated on held-out tasks"}


# ---- WS7 static-exposure arm (AUTH-082, 2026-12-19; additive: no other mode changes): no predictor; the `core_m` = 9 tools most often needed by train
# tasks (train-history-v0), declared for every task; control off; message layout. 9 = the mean declared count of the predictor in phase B.
def _static(model):
    return {"layout": LAYOUT_MESSAGE, "exposure": "core", "control": "off", "exposure_params": {"variant": "core", "core_m": 9}, "control_params": {},
            "why": "WS7 static exposure (AUTH-082): the 9 most frequently needed train tools for every task, no predictor, control off", "mode": "static",
            "evidence_class": "follow-up arm after the held-out analysis; not part of policy v0"}


def deployment_config(route, model, exposure_variant="h_like", control_variant="off", mode="resolved"):
    if mode == "static":
        return _static(model)
    if mode == "v0":
        return _v0(model)
    if mode == "v0_forcectl":
        return _v0(model, force_control="guard-safe")
    flags_in = []
    r = float(route["r"])
    p = float(route.get("write_premium", 1.0) or 1.0)
    if route.get("output_weight") is None:
        w = 4.0
        flags_in.append("output_weight missing: 4.0 assumed")
    else:
        w = float(route["output_weight"])
    warm = bool(route.get("cache_warm_expected", False))
    cache = "warm" if warm else "cold"
    for name, val in (("r", r), ("write_premium", p), ("output_weight", w)):
        lo, hi = _GRID_LIMITS[name]
        if not lo <= val <= hi:
            flags_in.append("%s=%g is outside the evaluated range [%g, %g] (extrapolated by the linear bill model; the cache behaviour is that of the Stage C routes)" % (name, val, lo, hi))
    if mode not in ("resolved", "point"):
        raise ValueError("mode must be 'v0', 'v0_forcectl', 'resolved' or 'point'")
    mk = _model_key(model)
    keys = [mk] if mk else sorted(_DATA["models"])
    decisions = {}
    notes = []
    evid = {}
    for k in keys:
        m = _DATA["models"][k]
        ch, nt, rat = decide(m["tables"], m["accuracy_flag"], _DATA["spass"][k], r, p, w, cache, mode=mode)
        decisions[k] = ch
        notes += [k + ": " + n for n in nt]
        evid[k] = {est: {c: [round(v, 3) for v in rat[est][c]] for c in ("ta/a1", "h/a1")} for est in rat}
    if mk is None:
        vals = set(decisions.values())
        choice = vals.pop() if len(vals) == 1 else "a1"
        head = "Unknown model %r: each Stage C model decides and the candidate is returned only if both agree (%s)." % (model, ", ".join("%s: %s" % (k, v) for k, v in decisions.items()))
    else:
        choice = decisions[mk]
        head = "Model %s." % mk
    extra = {"mode": mode, "cache_state_assumed": cache, "ratios_vs_A1_point_lo95_hi95": evid, "flags": flags_in + notes + ["intervals use 19 scenario clusters (unreliable at this size)"]}
    if choice == "a1":
        why = head + " Default kept: no candidate qualifies under mode=%s (r=%g, premium=%g, output weight=%g, %s cache)." % (mode, r, p, w, cache)
    elif choice == "h":
        why = head + " Initial exposure on (H-like), message layout: H qualifies under mode=%s (cheaper than A1 by the mode's criterion, below 1 on both estimands; r=%g, premium=%g, output weight=%g, %s cache)." % (mode, r, p, w, cache)
    else:
        why = head + " Array layout (TA) chosen under mode=%s: cheaper than A1 and than H (r=%g, premium=%g, output weight=%g, %s cache)." % (mode, r, p, w, cache)
    return _config(choice, exposure_variant, control_variant, why, extra)
