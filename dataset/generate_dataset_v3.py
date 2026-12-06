"""IEBS-12 v3.0.0: localized synthetic Magdum benchmark. No solvers run. Source registry and geographic points inherited from v2; not newly verified. Standard library only."""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import csv, json, math, random, hashlib

VERSION = '3.0.0'
SEED = 1702026
SIZE_COUNTS = {1:1,2:2,3:4,4:2,5:2,6:1}
PROFILE_COUNTS = {'none':7,'M':1,'A':1,'P':1,'MA':1,'MAP':1}
NEEDS = ['requires_step_free_access','requires_accessible_sanitation','requires_medical_power']
FEATURES = ['step_free_path','accessible_entrance','has_accessible_toilet','water_available','standby_power_operational','medical_power_compatible','health_station_operational']
PROFILE = {'barangay':'Magdum','city':'Tagum City','province':'Davao del Norte','country':'Philippines','psgc':'1102319010','population_2024':13331,'population_2020':13559,'reference_event':'February 2024 northeast monsoon and trough of LPA flooding','reported_evacuated_families':95,'reported_evacuated_persons':327,'historical_receiving_facility':'Col. Rosalio C. Saludares Elementary School','interpretation':'Historical counts are background only. A hypothetical localized batch of 12 households and 41 people is modeled; not a sample of identified evacuees or a reconstruction. Existing occupants are separate hypothetical people. Later facility information is not evidence of 2024 operation.','source_ids':['SRC01','SRC02','SRC03','SRC04']}
SOURCES = [
('SRC01','PSA PSGC: City of Tagum','2024 census','https://psa.gov.ph/classification/psgc/barangays/1102319000','Magdum code, population 13,331','observed official','Verified text'),
('SRC02','NDRRMC SitRep No. 8, combined effects of northeast monsoon and trough of LPA','February 2024','https://ndrrmc.gov.ph/attachments/article/4253/SitRep_No._8_for_the_Combined_Effects_of_Northeast_Monsoon_and_Trough_of_Low_Pressure_Area_LPA.pdf#page=112','Magdum row: 95 families, 327 persons, evacuated to Col. Saludares ES','observed official','Extracted table verified; screenshot unavailable'),
('SRC03','NDRRMC SitRep No. 10, hosted by AHA Centre','2024-02-12','https://adinet.ahacentre.org/assets/uploads/supported_doc/20240212-SitRep_No__10_for_the_Combined_Effects_of_Northeast_Monsoon_and_Trough_of_Low_Pressure_Area_LPA_Whole_Report.pdf#page=123','Corroborating Magdum row, not independent evacuation count','observed official','Indexed table; full PDF/screenshot unavailable'),
('SRC04','GMA Regional TV: Over 100 families in Tagum flee homes following flash flood','2024-12-12','https://www.gmanetwork.com/regionaltv/news/105584/over-100-families-in-tagum-flee-homes-following-flash-flood/story/','Separate December 11 flood, Saludares ES','reported','Not combined with February counts'),
('SRC05','NewsLine Philippines: Flash flood displaces over 100 families in Tagum City','2024-12','https://newsline.ph/tagum-city-flash-flood-evacuation-december-2024/','Purok 2A affected in separate December incident','reported','Not verified origin of February families'),
('SRC06','DepEd National Inventory Dashboard, Tagum City','accessed 2026-12-06','https://nid.deped.gov.ph/public-dashboard/region/Region%20XI/division/Tagum%20City?filter=with-projects','Schools 128775 and 305519 exist','observed official','Not shelter capacity or accreditation'),
('SRC07','Mapcarta / OpenStreetMap: Saludares ES','accessed 2026-12-06','https://mapcarta.com/W773674675','School map point 7.47311,125.84260','mapped secondary','Approximate facility location'),
('SRC08','TeacherPH: Magdum National High School (305519)','accessed 2026-12-06','https://www.teacherph.com/schools/davao-del-norte/tagum-city-capital/magdum-national-high-school-305519/','School map point 7.4613325,125.8257089','mapped secondary','Approximate facility location'),
('SRC09','Tagum City Civil Registrar: activity venue','2026-11-10','https://www.ccrotagum.com/news-updates_1/for-2026/november/2026-11-10','Magdum barangay gymnasium exists as activity venue','observed LGU','Not evidence of historical shelter use'),
('SRC10','Mapcarta / OpenStreetMap: Magdum Barangay Hall','accessed 2026-12-06','https://mapcarta.com/W990655161','Hall coordinates 7.46943,125.83445 used as gym proxy','mapped secondary + assumption','Not actual gym coordinates'),
('SRC11','Sphere Handbook, shelter and settlement standard 3','2018','https://hspstandards.org/foundations/','3.5 m2 living space per person planning reference','published standard','Net usable area assumed; not certified capacity'),
('SRC12','RA 12076, Sec. 4','2024-12-06','https://lawphil.net/statutes/repacts/ra2024/ra_12076_2024.html','Sanitation, health station, standby power, water infrastructure','legal context','Postdates February event; not historical compliance evidence'),
('SRC13','Revised IRR of BP 344','2024','https://ncda.gov.ph/revised-2024-rules-and-regulations-implementing-batas-pambansa-344/','Access path, entrance and toilet context','legal context','Simplified model, not accessibility audit'),
('SRC14','DILG FOI: Lists of Existing Evacuation Centers','2025-09-02','https://www.foi.gov.ph/agencies/dilg/lists-of-existing-evacuation-centers/','Referral to OCD for additional information','search limitation','No direct agency request made by project'),
('SRC15','Tsioulou et al., Natural Hazards, shelter suitability in Cagayan de Oro','2021','https://doi.org/10.1007/s11069-020-04380-3','Philippine shelter suitability and accessibility context','literature','Not a calibration dataset for Magdum'),
('SRC16','PSA, Davao del Norte Countryside in Figures, fifth edition','2015–2024','https://rsso11.psa.gov.ph/system/files/11RSSO-DEL-NORTE/Countryside%20in%20Figures/Attachments/Countryside%20in%20Figures%2C%20Fifth%20Edition.pdf#page=60','2020 Magdum population 13,559','observed official','Extracted table'),
('ASM01','Project modeling assumptions','2026-12-06','','Household size frequencies, need profiles, zones, occupancy, feature flags, floor areas, route and scenario perturbations','synthetic','v3 fixed before solver evaluation; not field verified; household sizes, profiles and origins deliberately specified')]
# Four synthetic centroids along the mapped facility corridor, not official purok coordinates.
# Z02 is approximately midway between S001 and the hall proxy; coarse distance resolution tests ties.
ZONES = [
 dict(zone_id='Z01',label='Northeastern cluster (Purok 2A-inspired)',latitude=7.4750,longitude=125.8440,household_count=4,provenance='Synthetic point near Saludares ES; not verified Purok 2A centroid',source_ids='SRC05;SRC07;ASM01'),
 dict(zone_id='Z02',label='North-central corridor cluster',latitude=7.47127,longitude=125.83860,household_count=3,provenance='Synthetic point between school and hall proxy; approximate geographic context',source_ids='SRC07;SRC10;ASM01'),
 dict(zone_id='Z03',label='Central corridor cluster',latitude=7.4680,longitude=125.8355,household_count=2,provenance='Synthetic point near hall reference',source_ids='SRC10;ASM01'),
 dict(zone_id='Z04',label='Southwestern cluster',latitude=7.4625,longitude=125.8270,household_count=3,provenance='Synthetic point near Magdum NHS',source_ids='SRC08;ASM01')]

def make_shelter(sid,name,kind,lat,lon,area,occupied,flags,designation,coord_status,sources):
    total = math.floor(area / 3.5)
    return dict(shelter_id=sid,name=name,facility_type=kind,latitude=lat,longitude=lon,coordinate_status=coord_status,designation_status=designation,source_ids=sources,assumed_net_usable_area_m2=area,space_standard_m2_per_person=3.5,modeled_total_capacity=total,existing_occupancy=occupied,capacity=total-occupied,is_operational=True,attribute_provenance='Hypothetical operating conditions; not actual facility audit',**dict(zip(FEATURES,flags)))

# Fixed designed profiles (not randomly sampled or tuned against solver outputs).
HOUSEHOLD_ROWS = [(3,'Z02','none'),(2,'Z03','none'),(4,'Z01','none'),(4,'Z01','M'),(1,'Z04','none'),(5,'Z02','none'),(3,'Z01','A'),(6,'Z04','none'),(2,'Z04','MAP'),(3,'Z03','P'),(5,'Z02','MA'),(3,'Z01','none')]
PROFILE.update(modeled_households=12, modeled_persons=41, model_scope='localized incoming evacuation batch')

def make_master():
    households=[dict(household_id=f'H{i:03}',size=n,origin_zone=z,requirement_profile=p,**dict(zip(NEEDS,[k in p.upper() for k in 'MAP']))) for i,(n,z,p) in enumerate(HOUSEHOLD_ROWS,1)]
    shelters=[
      make_shelter('S001','Col. Rosalio C. Saludares Elementary School','elementary school',7.47311,125.84260,105,8,[True,True,True,True,True,False,True],'historical evacuation use documented','mapped school point','SRC02;SRC06;SRC07;SRC11;ASM01'),
      make_shelter('S002','Magdum National High School','secondary school',7.4613325,125.8257089,63,6,[True,True,True,True,True,True,True],'hypothetical receiving facility','mapped school point','SRC06;SRC08;SRC11;ASM01'),
      make_shelter('S003','Magdum Barangay Gymnasium','gymnasium',7.46943,125.83445,56,4,[True,True,False,True,False,False,False],'hypothetical receiving facility','barangay hall proxy ONLY; actual gym location unknown','SRC09;SRC10;SRC11;ASM01')]
    for shelter in shelters:
        shelter['attribute_provenance']='Hypothetical operating conditions for a designated small receiving section; not a facility audit'
    return households,shelters

def haversine_m(lat1,lon1,lat2,lon2):
    p1,p2=map(math.radians,(lat1,lat2)); dp=p2-p1; dl=math.radians(lon2-lon1)
    a=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*6371000*math.asin(math.sqrt(min(1,max(0,a))))

def distances(hh,ss):
    zone_lookup={z['zone_id']:z for z in ZONES}
    return {h['household_id']:{s['shelter_id']:round(haversine_m(zone_lookup[h['origin_zone']]['latitude'],zone_lookup[h['origin_zone']]['longitude'],s['latitude'],s['longitude'])) for s in ss} for h in hh}

# Capacity modifications specify remaining spaces, with prior occupancy derived from total.
# Fixed scenarios are declared independently of algorithm performance.
CONFIGS = [
 dict(case_id='IEBS-01',case_name='Normal evacuation',category='normal',description='Baseline conditions; full coverage structurally feasible.'),
 dict(case_id='IEBS-02',case_name='Severe capacity deficit',category='stress',description='Higher existing occupancy at all facilities.',remaining={'S001':14,'S002':8,'S003':7}),
 dict(case_id='IEBS-03',case_name='Single-feature accessibility bottleneck',category='stress',description='Step-free entrances at S001 and S003 unavailable; S002 has limited remaining capacity.',remaining={'S001':24,'S002':7},features={'S001':{'accessible_entrance':False},'S003':{'accessible_entrance':False}}),
 dict(case_id='IEBS-04',case_name='Multi-group feature competition',category='stress',description='Mobility-only and sanitation-only alternatives exist; combined needs and medical needs compete for S002.',remaining={'S002':8},features={'S001':{'has_accessible_toilet':False},'S003':{'accessible_entrance':False,'has_accessible_toilet':True}}),
 dict(case_id='IEBS-05',case_name='Shelter closure',category='perturbation',description='S001 unavailable before a fresh allocation; no mid-event transfers modeled.',features={'S001':{'is_operational':False}}),
 dict(case_id='IEBS-06',case_name='Flood-inundated transit connection',category='perturbation',description='Hypothetical zone-to-shelter road restriction; not a modeled flood or verified route.',blocked=[['Z01','S001']]),
 dict(case_id='IEBS-07',case_name='Oversized household under late-arrival congestion',category='edge',description='Extreme late-arrival stress: all shelters nearly occupied; six-person household cannot fit anywhere.',remaining={'S001':4,'S002':5,'S003':5}),
 dict(case_id='IEBS-08',case_name='Distance ties',category='edge',description='All geographic distances coarsened to nearest 100 m; tied distances are resolution effects.',distance_resolution_m=100),
 dict(case_id='IEBS-09',case_name='Registration order sensitivity',category='robustness',description='Full population permuted without modifying facts or distances; compare canonical and 20 seeded registration orders.',order_seed=17009,replicate_seeds=list(range(17009,17029))),
 dict(case_id='IEBS-10',case_name='Unsatisfiable medical needs',category='failure',description='S002 standby power unavailable; no shelter satisfies modeled medical-power requirement.',features={'S002':{'standby_power_operational':False}}),
 dict(case_id='IEBS-11',case_name='Missing/unverified facility information',category='uncertainty',description='Accessible toilet information at S001 and medical-power compatibility at S002 unverified.',features={'S001':{'has_accessible_toilet':None},'S002':{'medical_power_compatible':None}}),
 dict(case_id='IEBS-12',case_name='Multiple simultaneous constraints',category='stress',description='Higher occupancy, degraded access, unknown medical compatibility and blocked connection.',remaining={'S001':15,'S002':9,'S003':7},features={'S001':{'accessible_entrance':False},'S002':{'medical_power_compatible':None},'S003':{'has_accessible_toilet':None}},blocked=[['Z04','S002']])]

def build_case(cfg,hh,ss,dm):
    hh,ss,dm=deepcopy((hh,ss,dm))
    for s in ss:
        sid=s['shelter_id']
        if sid in cfg.get('remaining',{}):
            s['existing_occupancy']=s['modeled_total_capacity']-cfg['remaining'][sid]
        s.update(cfg.get('features',{}).get(sid,{}))
        s['capacity']=s['modeled_total_capacity']-s['existing_occupancy'] if s['is_operational'] else 0
    resolution=cfg.get('distance_resolution_m',1)
    if resolution!=1:
        dm={h:{s:((d+resolution//2)//resolution)*resolution for s,d in row.items()} for h,row in dm.items()}
    blocked={tuple(x) for x in cfg.get('blocked',[])}
    route={h['household_id']:{s['shelter_id']:(h['origin_zone'],s['shelter_id']) not in blocked for s in ss} for h in hh}
    if 'order_seed' in cfg: random.Random(cfg['order_seed']).shuffle(hh)
    return dict(case_id=cfg['case_id'],case_name=cfg['case_name'],category=cfg['category'],description=cfg['description'],data_source='community-grounded localized synthetic model',optional_extension=False,households=hh,shelters=ss,distance_m=dm,route_open=route,distance_resolution_m=resolution)

# Direct truth-table checks for data validation only. Stage 5 will derive capabilities using forward chaining.
def status(h,s,open_route):
    required=[s['is_operational'],open_route]
    for need,fields in zip(NEEDS,[FEATURES[:2],FEATURES[2:4],FEATURES[4:]]):
        if h[need]: required.extend(s[k] for k in fields)
    return 'ineligible' if False in required else 'unverified' if None in required else 'eligible'

def validate(hh,ss,dm,cases):
    assert len(hh)==12 and sum(h['size'] for h in hh)==41
    assert Counter(h['size'] for h in hh)==SIZE_COUNTS
    assert Counter(h['requirement_profile'] for h in hh)==PROFILE_COUNTS
    assert Counter(h['origin_zone'] for h in hh)=={z['zone_id']:z['household_count'] for z in ZONES}
    assert sum(s['modeled_total_capacity'] for s in ss)==64 and sum(s['capacity'] for s in ss)==46
    assert len(cases)==12 and len({c['case_id'] for c in cases})==12
    hmaster={h['household_id']:h for h in hh}; smaster={s['shelter_id']:s for s in ss}; assert len(hmaster)==12 and len(smaster)==3
    metrics=[]; fixtures={}
    for c in cases:
        H,S=c['households'],c['shelters']; sidset=set(smaster); cid=c['case_id']; assert len(H)==12 and {h['household_id']:h for h in H}==hmaster
        assert len(S)==3 and {s['shelter_id'] for s in S}==sidset
        assert all(type(h['size']) is int and h['size']>0 and all(type(h[k]) is bool for k in NEEDS) for h in H)
        for s in S:
            assert all(s[k] is None or type(s[k]) is bool for k in FEATURES)
            assert type(s['is_operational']) is bool and 0<=s['existing_occupancy']<=s['modeled_total_capacity']
            assert s['capacity']==(s['modeled_total_capacity']-s['existing_occupancy'] if s['is_operational'] else 0)
            assert all(s[k]==smaster[s['shelter_id']][k] for k in ('latitude','longitude','modeled_total_capacity','name'))
        assert set(c['distance_m'])==set(c['route_open'])==set(hmaster)
        E={}; fitting_sets={}; ties=0; blocked=0; no_eligible=0; no_fit=0; static_people=0
        for h in H:
            hid=h['household_id']; assert set(c['distance_m'][hid])==set(c['route_open'][hid])==sidset
            assert all(type(v) is int and v>=0 for v in c['distance_m'][hid].values())
            assert all(type(v) is bool for v in c['route_open'][hid].values())
            E[hid]={s['shelter_id']:status(h,s,c['route_open'][hid][s['shelter_id']]) for s in S}
            options=[s for s in S if E[hid][s['shelter_id']]=='eligible']
            no_eligible+=not options
            fit=[s for s in options if s['capacity']>=h['size']]
            no_fit+=not fit
            fitting_sets[hid]={s['shelter_id'] for s in fit}
            static_people+=h['size'] if fit else 0
            ds=[c['distance_m'][hid][s['shelter_id']] for s in fit]; ties+=len(ds)!=len(set(ds))
            blocked+=sum(not x for x in c['route_open'][hid].values())
        counts=Counter(v for r in E.values() for v in r.values()); totalcap=sum(s['capacity'] for s in S)
        # For every shelter subset T, households confined to T cannot exceed its capacity.
        # The empty set also captures all households with no individually fitting destination.
        sorted_sids=sorted(sidset); cap_by_id={s['shelter_id']:s['capacity'] for s in S}
        subset_bound=41
        for mask in range(1<<len(sorted_sids)):
            subset={sid for i,sid in enumerate(sorted_sids) if mask & (1<<i)}
            confined=sum(h['size'] for h in H if fitting_sets[h['household_id']]<=subset)
            subset_bound=min(subset_bound,41-max(0,confined-sum(cap_by_id[sid] for sid in subset)))
        m=dict(case_id=cid,households=len(H),demand=41,remaining_capacity=totalcap,capacity_only_upper_bound=min(41,totalcap),population_upper_bound=min(41,totalcap,static_people,subset_bound),eligible_pairs=counts['eligible'],ineligible_pairs=counts['ineligible'],unverified_pairs=counts['unverified'],blocked_pairs=blocked,households_without_eligible_shelter=no_eligible,households_without_individually_fitting_shelter=no_fit,households_with_equal_feasible_distances=ties)
        metrics.append(m); fixtures[cid]={'expected_status':E,'structural_metrics':m}
        # Scenario conditions, not solver outcomes.
        if cid=='IEBS-01':
            # A manually specified feasibility witness, checked only here and not exported as a label.
            witness={'S001':['H003','H004','H006','H007','H011'], 'S002':['H008','H009','H010'], 'S003':['H001','H002','H005','H012']}
            assert sorted(h for ids in witness.values() for h in ids)==sorted(hmaster)
            for sid,ids in witness.items():
                assert sum(hmaster[h]['size'] for h in ids)<=cap_by_id[sid]
                assert all(E[h][sid]=='eligible' for h in ids)
        elif cid=='IEBS-02': assert totalcap<41
        elif cid=='IEBS-03': assert sum(h['size'] for h in H if h[NEEDS[0]])>7 and totalcap>=41 and all(E[h['household_id']]['S001']=='ineligible' and E[h['household_id']]['S003']=='ineligible' for h in H if h[NEEDS[0]])
        elif cid=='IEBS-04':
            forced=[h for h in H if sum(h[k] for k in NEEDS)>=2 or h[NEEDS[2]]]
            assert len(forced)>=2 and sum(h['size'] for h in forced)>8 and totalcap>=41
            assert all(h['size']<=8 for h in forced)
            assert any(h['requirement_profile']=='M' and E[h['household_id']]['S001']=='eligible' for h in H)
            assert any(h['requirement_profile']=='A' and E[h['household_id']]['S003']=='eligible' for h in H)
            assert all([sid for sid,v in E[h['household_id']].items() if v=='eligible']==['S002'] for h in forced)
        elif cid=='IEBS-05': assert sum(not s['is_operational'] for s in S)==1 and totalcap==24
        elif cid=='IEBS-06': assert blocked==4 and all(not c['route_open'][h['household_id']]['S001'] for h in H if h['origin_zone']=='Z01')
        elif cid=='IEBS-07': assert max(h['size'] for h in H)>max(s['capacity'] for s in S) and no_fit==1
        elif cid=='IEBS-08': assert ties>metrics[0]['households_with_equal_feasible_distances'] and all(d%100==0 for row in c['distance_m'].values() for d in row.values())
        elif cid=='IEBS-09': assert H!=hh and S==ss and c['distance_m']==dm and all(all(row.values()) for row in c['route_open'].values())
        elif cid=='IEBS-10': assert all(all(v=='ineligible' for v in E[h['household_id']].values()) for h in H if h[NEEDS[2]])
        elif cid=='IEBS-11': assert counts['unverified']>0 and counts['ineligible']>0
        elif cid=='IEBS-12': assert totalcap<41 and blocked>0 and counts['unverified']>0
    return metrics,fixtures

def write_json(path,obj): path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def generate(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    hh,ss=make_master();dm=distances(hh,ss);cases=[build_case(c,hh,ss,dm) for c in CONFIGS]
    metrics,fixtures=validate(hh,ss,dm,cases)
    write_json(root/'community_profile.json',PROFILE)
    write_csv(root/'households.csv',hh);write_csv(root/'shelters.csv',ss);write_csv(root/'origin_zones.csv',ZONES)
    write_csv(root/'distance_matrix.csv',[dict(household_id=h['household_id'],origin_zone=h['origin_zone'],shelter_id=s['shelter_id'],distance_m=dm[h['household_id']][s['shelter_id']],method='Haversine geographic proxy') for h in hh for s in ss])
    write_json(root/'scenario_configurations.json',{'version':VERSION,'seed':SEED,'configs':CONFIGS})
    write_csv(root/'source_registry.csv',[dict(zip(['source_id','title','date','url','supports','classification','verification_note'],r)) for r in SOURCES])
    write_json(root/'IEBS-12_v3.json',dict(dataset_name='Inclusive Evacuation Benchmark Suite — Magdum',version=VERSION,seed=SEED,data_source='community-grounded localized synthetic; no individual real records',community=PROFILE,units={'size':'persons','capacity':'remaining usable person-spaces','distance_m':'integer meters; geographic proxy','objective_travel_cost':'person-meters'},core_case_ids=[c['case_id'] for c in cases],optional_case_ids=[],cases=cases))
    write_json(root/'expected_conditions_v3.json',dict(version=VERSION,purpose='Structural and truth-table test fixtures only; never supply to solvers; no optimality labels or assignments.',cases=fixtures))
    write_csv(root/'scenario_validation_summary.csv',metrics)
    order_seeds=CONFIGS[8]['replicate_seeds'];orders=[]
    for seed in order_seeds:
        ids=[h['household_id'] for h in hh];random.Random(seed).shuffle(ids);assert set(ids)==set(dm);orders.append({'seed':seed,'household_order':ids})
    assert len({tuple(o['household_order']) for o in orders})==20
    assert all(o['household_order']!=[h['household_id'] for h in hh] for o in orders)
    write_json(root/'registration_orders.json',{'canonical_order':[h['household_id'] for h in hh],'orders':orders})
    print('PASS: 12 households, 41 people, 3 facilities, 4 origin zones, 36 baseline distances.')
    print('PASS: 12 scenarios x 12 households = 144 household instances; 432 pairings; 20 distinct full-population registration permutations.')
    for m in metrics: print(m['case_id'],m['remaining_capacity'],m['eligible_pairs'],m['ineligible_pairs'],m['unverified_pairs'],m['households_without_individually_fitting_shelter'],m['households_with_equal_feasible_distances'])
    return metrics

if __name__=='__main__':
    import sys
    generate(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
