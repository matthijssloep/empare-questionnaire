# Generates SoSci Survey project XML for EMPARE V02 (15 Dec 2026)
from xml.sax.saxutils import escape as esc
DK="Don't know"; NA="Not applicable"

def attrs(d):
    return '<attributes.specific program="ofb">\n'+''.join(f'<attr id="{k}">{esc(str(v))}</attr>\n' for k,v in d.items())+'</attributes.specific>\n'

def item(text,i,pos,extra='',a=None):
    a=dict(a or {}); 
    return f'<item>\n<text>{esc(text)}</text>\n{extra}'+attrs({'id':i,'pos':pos,**a})+'</item>\n'

class Q:
    def __init__(s,desc,cls,title,expl='',opts=(),residual=(),req=True,qa=None,items_extra=None,labels=None,item_attrs=None,ids=None):
        s.__dict__.update(locals()); del s.__dict__['s']
def qxml(q,qid,pos):
    out=f'<question>\n<description>{esc(q.desc)}</description>\n<class>{q.cls}</class>\n<title>{esc(q.title)}</title>\n'
    out+=(f'<explanation>{esc(q.expl)}</explanation>\n' if q.expl else '<explanation />\n')
    out+='<inputPosition>right</inputPosition>\n'
    if q.labels:
        out+='<labels>\n'+''.join(f'<li i="{k+1}">{esc(l)}</li>\n' for k,l in enumerate(q.labels))+'</labels>\n'
    out+='<order>default</order>\n'
    if q.residual:
        out+='<residualOptions>\n'+''.join(f'<li i="{k}">{esc(l)}</li>\n' for k,l in enumerate(q.residual))+'</residualOptions>\n'
    a={'id':qid,'pos':pos}
    if q.cls=='scale': a.update({'scale.display':'complete','scale.niveau':len(q.labels),'scale.direction':'down'})
    if q.cls=='TextContent': a.update({'alignment':'default','character':'plain'})
    elif q.req: a['restrictions.answered']='yes'
    a.update(q.qa or {})
    out+=attrs(a)
    ex=q.items_extra or {}; ia=q.item_attrs or {}; ids=q.ids or {}
    for k,o in enumerate(q.opts):
        i=ids.get(k+1,k+1)
        out+=item(o,i,k+1,ex.get(k+1,''),ia.get(k+1))
    return out+'</question>\n'

EXC='<exclusive>yes</exclusive>\n'; OTH='<textinput>yes</textinput>\n'
def excl(*n): return {k:EXC for k in n}

S=[]  # (sid, title, [Q,...])
ROLES=["Registry lead or principal investigator","Registry manager or coordinator","Data protection officer","Governance, legal or compliance officer","Data manager","Volunteer"]
EU=["Austria","Belgium","Bulgaria","Croatia","Cyprus","Czechia","Denmark","Estonia","Finland","France","Germany","Greece","Hungary","Ireland","Italy","Latvia","Lithuania","Luxembourg","Malta","Netherlands","Poland","Portugal","Romania","Slovakia","Slovenia","Spain","Sweden"]
G1=("‘Medical registry’: an organised system designed for the long term that uses observational methods to collect uniform data, without additional intervention, on a population that is defined by a particular disease or group of diseases, a particular condition, particular treatment procedures, participation in particular screening examinations or a particular exposure, and that is followed over time.")

TX=[ # TX01..TX06
 Q("Introduction","TextContent","EMPARE – European registry operator survey",
   "EMPARE, a working group of the European Federation for Medical Informatics (EFMI), is mapping medical registries in Europe and asking how their operators experience the legal framework and prepare for the European Health Data Space (EHDS, Regulation (EU) 2025/327).\n\nThis survey is addressed to persons who lead or govern a registry. Please complete one questionnaire per registry; if you are responsible for several registries, please answer separately for each. Please answer all questions for the registry you describe, not for your organisation as a whole. Responses from several registries in the same country are very welcome.\n\nCompletion takes about 25 minutes. Participation is voluntary; you can stop at any time. 'Don't know' is always an acceptable answer.\n\nResults are published only in aggregated form, country results only where enough registries have responded. How we process your answers: [privacy notice, link to be added]."),
 Q("G1 working definition","TextContent","Working definition of a registry",G1),
 Q("Heading C-I","TextContent","Part C-I: Facts about the legal basis of your registry","Please answer as far as you know; 'Don't know' is a valid answer."),
 Q("Heading C-II","TextContent","Part C-II: Your experience with the legal framework",""),
 Q("Heading C-III","TextContent","Part C-III: The EHDS – your registry's role and preparation (to your knowledge)",""),
 Q("Heading C-IV","TextContent","Part C-IV: Gaps and level of action",""),
]
S.append(("TX","Texts and headings",TX))

PR=[
 Q("P01 eligibility","select","Are you responsible for, or authorised to answer on behalf of, the registry you will describe in this survey?","If you are responsible for several registries, please complete one questionnaire per registry.",["Yes","No"]),
 Q("P02 country","dropdown","In which country is the organisation that operates the registry established?","",EU+["Iceland","Liechtenstein","Norway","Switzerland","United Kingdom","Other country outside the EU/EEA"]),
 Q("P03 primary role","select","Which role best describes your primary position with respect to the registry? Please choose one.","",ROLES),
 Q("P04 registry name","text","Full name of the registry, in English if available, with the acronym in brackets.","The name is used only to detect duplicate responses and to match the registry with public directories. It will not be published without your consent.",["Registry name"],item_attrs={1:{'restrictions.max':150}}),
 Q("P05 definition fit","select","Does this definition describe your registry?","",["Yes","Partly","No"],residual=[DK]),
 Q("P06 definition change","text","What would need to change or be added to the definition so that it fits your registry?","",["Your answer"],req=False,item_attrs={1:{'restrictions.max':500}}),
 Q("P07 registry category","select","Which category best describes your registry? Please choose the main one.","A population-based registry covers everyone in a defined geographical or administrative population, irrespective of disease. A disease- or condition-specific registry covers persons defined by a disease, condition, procedure or treatment, irrespective of population.",
   ["Population-based or public health registry (e.g., population-based cancer registry, birth registry)","Medical registry: population defined by a disease, condition, procedure or treatment (incl. quality registries)","Mortality registry (deaths, causes of death)","Registry for medicinal products or medical devices (e.g., implant registry)","Clinical Audit Registry","Other type"],residual=[DK]),
 Q("P08a geographic area","select","From which geographic area does the registry collect data? If several apply, please choose the widest.","",
   ["Single site / local (e.g. one city or municipality)","Regional (sub-national)","Nationwide","Several countries in Europe, all within the EU/EEA (the 27 EU Member States plus Iceland, Liechtenstein and Norway)","Several countries in Europe, including at least one outside the EU/EEA (e.g. UK, Switzerland)","Several continents or worldwide (global)"],residual=[DK,NA]),
 Q("P09 operator type","select","What type of organisation operates the registry, i.e. is responsible for it? Please choose the main operator.","",
   ["Public authority or agency","University or research institute","Hospital or other healthcare provider","Scientific or medical society or other health professionals' organisation","Patient organisation","Health insurance fund","International or supranational body","Private for-profit company","Non-profit organisation or foundation (e.g., charity, non-profit limited company)"],residual=[DK,NA]),
 Q("P10 legal entity","select","Which of the following describes the legal entity that operates the registry?","The answer refers to the legal entity as a whole, regardless of how many registries it operates.",
   ["A natural person (e.g., an individual researcher or physician)","A legal entity with fewer than 10 staff and an annual turnover and/or annual balance sheet total of no more than EUR 2 million (micro-enterprise)","A larger legal entity (e.g., a university, hospital or authority hosting the registry)"],residual=[DK,NA]),
 Q("P11 observation units","text","Approximately how many observation units (persons, cases or records) are included in the registry?","Please provide your best estimate; if exact figures are unavailable, please round. If the registry has not yet included any observation units, please enter 0.",
   ["Total number of observation units currently included","Number of observation units newly included per year (average of the last 3 full calendar years; if the registry has existed for less than 3 years, the average since its start; if it started less than one year ago, your best estimate for a full year)"],
   item_attrs={1:{'restrictions.charset':'number','restrictions.min':0,'dkText':DK},2:{'restrictions.charset':'number','restrictions.min':0,'dkText':DK}}),
 Q("P12 legal confidence","select","How confident are you in answering questions about the legal framework of your registry?","",["Very confident","Fairly confident","Not very confident","Not at all confident"]),
 Q("P03 multiple roles","select","Are you fulfilling multiple roles?","",["Yes","No"]),
 Q("P03 additional roles","checkbox","Please choose the additional role(s).","",ROLES,req=False),
 Q("P08b institutions","select","From how many institutions does the registry collect data?","",
   ["A single institution (e.g. one hospital, clinic or laboratory)","A small number of institutions (2–5)","Multiple institutions (6–20)","Many institutions (more than 20)","Not limited to specific institutions (e.g. population-based or open participation, such as via registries, insurers or self-reporting)"],residual=[DK,NA]),
]
S.append(("PR","Introduction & registry profile",PR))

def mc(desc,title,opts,exc_n,maxsel=None,other=(),expl='',req=True,ids=None):
    ex=excl(*exc_n)
    for o in other: ex[o]=OTH
    return Q(desc,"checkbox",title,expl,opts,req=req,qa=({'restrictions.max':maxsel} if maxsel else None),items_extra=ex,ids=ids)

LA=[
 Q("A01 start year","text","In which year did the registry start collecting data (first observation unit collected)?","",["Year"],req=False,item_attrs={1:{'restrictions.charset':'year','restrictions.min':1900,'restrictions.max':2026,'dkText':DK}}),
 mc("A02 purposes","What are the main purposes of the registry? Please select up to three.",["Quality assurance or benchmarking of care","Clinical or epidemiological research","Public health monitoring or surveillance","Safety or effectiveness of medicinal products or medical devices (incl. regulatory or HTA use)","Health care planning or policy","Official statistics or reporting to national or international bodies","Support of individual patient care",DK,NA],(8,9),3),
 mc("A03 data sources","Where does the registry's data come from? Please select all that apply.",["Entered manually by health professionals (incl. registry staff) specifically for the registry (from both paper and electronic records)","Transferred from electronic health records or hospital information systems","Reported by patients (e.g., questionnaires)","Administrative or claims data","Other registries or official records (e.g., population or death records)","Laboratory, imaging or biobank data",DK,NA],(7,8)),
 Q("A04 linkage","select","Does the registry link its data with data from other sources at the level of individual persons?","Other sources are, for example, hospital discharge data, other registries, or population and death records.",["Yes, routinely","Yes, for specific projects only","No"],residual=[DK,NA]),
 Q("A05 data made available","select","In the last three years, has the registry made data available to users outside the operating organisation?","",["Yes, including individual-level data (e.g., pseudonymised)","Yes, only aggregated or anonymised data","No"],residual=[DK,NA]),
 mc("A06 recipients","Who received data from the registry? Please select all that apply.",["Academic researchers in the same country","Academic researchers in other EU/EEA countries","Recipients outside the EU/EEA countries","Pharmaceutical or medical device companies","Public authorities, regulators or HTA bodies",DK,NA],(6,7)),
 Q("A07 access decisions","select","Who decides on requests from external users for access to registry data?","",["A committee of the registry (e.g., use and access committee, steering or scientific committee; may include external members)","Management or administration of the operating organisation","An external authority or body","No formal procedure (case by case)","The registry does not grant external access"],residual=[DK]),
 mc("A08a standards","Which of the following standards does the registry use? Please select all that apply.",["A common data model or common data set (e.g., OMOP CDM, domain-specific common data sets)","HL7 FHIR for data exchange","A metadata standard for describing the dataset (e.g., DCAT-AP or HealthDCAT-AP)","Standardised definitions of data elements (e.g., ISO/IEC 11179)","None of these",DK,NA],(5,6,7)),
 mc("A09 directories","In which public directories or catalogues is the registry currently listed? Please select all that apply.",["A national registry directory or national health data catalogue","HMA-EMA Catalogue of real-world data sources","European Directory of Registries of the EU Rare Disease Platform (ERDRI)","A study register (e.g., ClinicalTrials.gov)","Another international directory","Not listed in any directory",DK,NA],(6,7,8)),
 mc("A10 funding","How is the registry currently funded? Please select all that apply.",["Permanent public funding (national or regional)","Time-limited public grants (national or EU)","Own budget of the host organisation","Industry funding","Charity or patient organisation funding","Fees or contributions from participating sites or data users",DK,NA],(7,8)),
 Q("A11 staff and volunteers","text","Staff and volunteers","",["How many staff, in full-time equivalents, work for the registry?","How many unpaid volunteers work for the registry?"],
   item_attrs={1:{'restrictions.charset':'decimal','restrictions.min':0,'dkText':DK},2:{'restrictions.charset':'number','restrictions.min':0,'dkText':DK}}),
 Q("A01 not applicable","checkbox","If the registry has not yet started collecting data:","",["Not applicable (not yet collecting)"],req=False),
 mc("A08b terminologies","Which of the following terminologies does the registry use? Please select all that apply.",["International classifications (e.g., ICD)","Clinical terminology: SNOMED CT","Clinical terminology: LOINC","Clinical terminology: ORPHAcodes","None of these",DK,NA],(5,6,7)),
]
S.append(("LA","Module A – Landscape",LA))

CHL=["Major challenge","Minor challenge","Not a challenge"]
CH=[
 Q("B01 challenges today","scale","How much of a challenge is each of the following for the operation of your registry today?","",["Securing long-term funding","Recruiting and retaining qualified staff","Data quality and completeness","Technical infrastructure and IT","Interoperability and data exchange with other data systems (e.g., harmonising data with similar datasets)","Working with industry partners"],residual=[DK,NA],labels=CHL),
 Q("B02 expected EHDS challenges","scale","Regardless of whether your registry is formally obliged: how much of a challenge do you expect each of the following to be?","Under the EHDS, health data holders describe their datasets for a national dataset catalogue and make data available to the health data access body when a data permit has been issued or a health data request has been approved.",
   ["Preparing and updating a dataset description","Managing patients' opt-out from secondary use under the EHDS alongside the registry's own consent or objection rules","Covering the costs of preparing data for external users","Keeping the registry's own rules and committees involved in decisions on data use","Ensuring that external users interpret the registry data correctly","Maintaining the trust of patients and data providers"],residual=[DK,NA],labels=CHL),
 Q("B03 overall EHDS effect","select","Overall, how do you expect the EHDS to affect your registry?","",["Very negatively","Rather negatively","Neither positively nor negatively","Rather positively","Very positively"],residual=[DK]),
 mc("B04 opportunities","Which opportunities do you see for your registry arising from the EHDS? Please select up to three.",["Greater visibility of the registry's data","Access to data from other sources for linkage (e.g., electronic health records)","More research collaboration, including cross-border","More uniform data access procedures","Other opportunities, please specify:","No opportunities expected",DK],(6,7),3,other=(5,)),
 mc("B05 measures","Which measures has your registry taken or planned in response to the EHDS? Please select all that apply.",["Improve or create documentation and metadata of the dataset","Adopt or extend data standards","Seek additional funding","In-house or external training of registry staff","Join a network or use an intermediary for EHDS tasks","Explore the simplified access procedure for 'trusted health data holders' (Art. 72 EHDS)","Reduce data collection or consider closing the registry","Wait for national guidance before acting","No measures taken or planned",DK],(9,10)),
 mc("B06 support","What kind of support would help your registry most with EHDS-related requirements? Please select up to three.",["Guidance on how the EHDS applies to registries","Templates (e.g., for dataset descriptions or data access agreements)","Financial support","Legal advice or support","Technical tools or infrastructure","Training for registry staff","Services of a network or intermediary","Other, please specify:","No support needed",DK],(9,10),3,other=(8,)),
 Q("B05a EHDS preparation","select","How far has your registry got in preparing for its tasks under the EHDS?","",["Not started","Planned","Started","Completed"],residual=[DK,"Not applicable (registry not affected)"]),
]
S.append(("CH","Module B – Challenges",CH))

LF=[
 mc("C01a GDPR legal basis","Under the General Data Protection Regulation (GDPR), on which legal basis does the registry process personal data? Please select all that apply.",["Explicit consent of the persons included","A legal obligation of the operating organisation, laid down in EU or national law","A task carried out in the public interest or in the exercise of official authority, laid down in EU or national law","Legitimate interests of the operating organisation","Other basis, please specify:",DK,"Not applicable (no personal data)"],(6,7),other=(5,),expl="The legal basis under the GDPR is the ground that makes the processing of personal data lawful, for example consent, a legal obligation or a task in the public interest. For health data, an additional condition under Art. 9(2) GDPR applies."),
 mc("C01b legal instruments","Which legal instruments govern the establishment, organisation and operation of the registry? Please select all that apply.",["A law or regulation specifically for this registry or this type of registry","A national health data or research data law that is not specific to registries","A decree or implementing regulation (e.g., royal or ministerial decree)","An authorisation or decision of a competent authority (e.g., data protection supervisory authority, ethics committee)","A contract or official mandate (e.g., commissioning by an authority)","No specific instrument beyond the GDPR",DK,NA],(6,7,8),expl="The legal framework of the registry: all instruments that establish and govern the registry. Several instruments often apply at the same time."),
 mc("C02 level of instruments","At which level were these legal instruments enacted? Please select all that apply.",["EU level (directly applicable EU regulation)","National level","Regional level (e.g., state, region, autonomous community)",DK,NA],(4,5)),
 Q("C03 references","text","If possible, please give the references of the main legal instrument(s) beyond GDPR: title, article or section, and a web link. Please do not enter names of persons.","Format: Title; Art./Section; URL",["References"],req=False,item_attrs={1:{'restrictions.max':400}}),
 Q("C04 inclusion","select","How are persons currently included in the registry?","This question is about inclusion in the registry, not about the legal basis under the GDPR.",["With their consent (opt-in)","Without consent, but with a right to object (opt-out)","Without consent and without a right to object","Different rules for different data providers or data types"],residual=[DK,NA]),
 Q("C05 reporting duty","select","Are data providers (e.g., hospitals or physicians) legally required to report data to the registry?","",["Yes, all data providers","Yes, some data providers","No"],residual=[DK,NA]),
 mc("C06 basis for linkage","What allows the registry to link data with other sources? Please select all that apply.",["An explicit provision in a registry-specific law","A general legal provision on research or health data use","Consent of the persons concerned","Case-by-case approval by an authority or ethics committee","A data-sharing or linkage agreement",DK,NA],(6,7)),
 mc("C07 basis for data sharing","What allows the registry to make data available to external users for research? Please select all that apply.",["An explicit provision in a registry-specific law","A general legal provision on research or health data use","Consent of the persons concerned","Case-by-case approval by an authority or ethics committee",DK,NA],(5,6)),
 Q("C08 transfer rules","select","Are there specific rules for transferring the registry's personal data to other countries?","",["Yes, in the registry's own legal basis or contracts","No, only the general data protection rules apply","Only anonymised or aggregated data are transferred abroad","Only federated or remote analyses are run; no individual-level data leave the country","No personal data are transferred abroad"],residual=[DK,NA]),
 Q("C09 barriers and enablers","scale","How does each of the following affect your registry's work?","",["Requirements for obtaining and managing consent","Rules on linking registry data with other data sources","Differences in rules between regions or institutions in your country","Approval procedures (e.g., ethics, data protection, authorities) and their duration","Technical requirements to ensure legal compliance","Rules on sharing data with other countries"],residual=[DK,NA],labels=["Mainly a barrier","Neither","Mainly an enabler"]),
 Q("C10 health data holder","select","Do you consider the organisation operating your registry to be a 'health data holder' under the EHDS?","Under the EHDS, a health data holder is an organisation or person in the health or care sector that has the right or obligation, as controller or joint controller, to process personal electronic health data. Natural persons and micro-enterprises are exempt from the duties unless national law provides otherwise.",["Yes","No","Unclear to us","Not yet assessed"],residual=[DK]),
 Q("C11 familiarity dataset description","select","How familiar are you with the EHDS requirements for describing datasets (dataset description for the national dataset catalogue)?","",["Familiar with the details","Familiar with the general requirement","Have only heard of it","Not familiar"]),
 Q("C13 aware of implementation","select","Are you aware of national implementation of the EHDS in your country?","",["Yes","No"]),
 Q("C13 implementation status","scale","To your knowledge, what is the current status in your country of the following?","",["National legislation supplementing the EHDS rules on secondary use","Designation of the health data access body or bodies","Rules allowing health data intermediation entities to fulfil duties of health data holders","Rules on fees for making health data available","A national dataset catalogue for health data"],residual=["I don't know"],labels=["Not started","In preparation","In place"]),
 Q("C14 competent HDAB","select","The EHDS contains a rule on which health data access body decides on access to data from cross-border registries (Art. 76). To your knowledge, is it clear which health data access body would be competent for your registry?","",["Yes, it is clear","No, it is unclear","I was not aware of this rule"],residual=["I don't know"]),
 mc("C17 most urgent topics","Which of these topics are the most urgent for your registry? Please select up to two.",["Legal framework for registries","Rules on linking registry data","Procedures and time limits for data access","Funding of registry tasks under the EHDS","Cross-border use of registry data","Recognition of registries' own governance in EHDS access procedures","None is urgent",DK],(7,8),2),
]
S.append(("LF","Module C – Legal framework and EHDS preparedness",LF))
CL=[Q("Z01 follow-up interview","select","Would you be willing to take part in a follow-up interview of about 45 minutes?","",["Yes – you will be redirected to a separate contact form","No"],req=False)]
S.append(("CL","Closing",CL))

# ---- questionnaire pages ----
iid=[0]
def nid(): iid[0]+=1; return iid[0]
def q(x): return f'<question id="{x}" intID="{nid()}" />'
def php(code): return f'<php intID="{nid()}"><![CDATA[\n{code}\n]]></php>'
def page(ident,*els): return f'<page ident="{ident}" intID="{nid()}">\n'+'\n'.join(els)+'\n</page>\n'
P=[
 page("intro",q("TX01")),
 page("pr1",q("PR01")),
 page("pr2",php("if (value('PR01') == 2) {\n  goToPage('end');\n}"),q("PR02"),q("PR03"),q("PR13"),q("PR04"),q("TX02"),q("PR05")),
 page("pr3",php("if (value('PR13') == 1) {\n  question('PR14');\n}\nif (value('PR05') == 2 or value('PR05') == 3) {\n  question('PR06');\n}"),q("PR07"),q("PR08"),q("PR15"),q("PR09")),
 page("pr4",q("PR10"),q("PR11"),q("PR12")),
 page("la1",q("LA01"),q("LA12"),q("LA02"),q("LA03"),q("LA04"),q("LA05")),
 page("la2",php("if (value('LA05') == 1 or value('LA05') == 2) {\n  question('LA06');\n}"),q("LA07"),q("LA08"),q("LA13"),q("LA09"),q("LA10"),q("LA11")),
 page("ch1",q("CH01"),q("CH02"),q("CH03")),
 page("ch2",q("CH04"),q("CH05"),q("CH07"),q("CH06")),
 page("lf1",q("TX03"),q("LF01"),q("LF02")),
 page("lf2",
   php("// C01b options 1-4 -> C02; options 1-5 -> C03 (multiple choice: 2 = checked)\n$c01b_1to4 = (value('LF02_01') == 2 or value('LF02_02') == 2 or value('LF02_03') == 2 or value('LF02_04') == 2);\n$c01b_5 = (value('LF02_05') == 2);\nif ($c01b_1to4) {\n  question('LF03');\n}\nif ($c01b_1to4 or $c01b_5) {\n  question('LF04');\n}"),
   q("LF05"),q("LF06"),
   php("// A04 yes -> C06; A05 yes -> C07; P08a several countries/worldwide or A06 abroad -> C08\nif (value('LA04') == 1 or value('LA04') == 2) {\n  question('LF07');\n}\nif (value('LA05') == 1 or value('LA05') == 2) {\n  question('LF08');\n}\n$p08_multi = in_array(value('PR08'), array(4, 5, 6));\n$a06_abroad = (value('LA06_02') == 2 or value('LA06_03') == 2);\nif ($p08_multi or $a06_abroad) {\n  question('LF09');\n}")),
 page("lf3",q("TX04"),q("LF10")),
 page("lf4",q("TX05"),q("LF11"),q("LF12"),q("LF13")),
 page("lf5",php("if (value('LF13') == 1) {\n  question('LF14');\n}\nif (in_array(value('PR08'), array(4, 5, 6))) {\n  question('LF15');\n}"),q("TX06"),q("LF16")),
 page("cl",q("CL01")),
]
content='<?xml version="1.0"?>\n<questionnaire>\n\n'+'\n'.join(P)+'\n</questionnaire>'
goodbye=('<h1>Thank you for your participation!</h1>\n<p>Your answers have been saved. You can now close the browser window.</p>')

out=['<?xml version="1.0" encoding="UTF-8" ?>','<!DOCTYPE surveyProject SYSTEM "https://www.soscisurvey.de/templates/doctype.survey.dtd">',
 '<surveyProject version="2.5" timestamp="2026-12-16 15:00:00" program="oFb" progversion="4.0.04 1430">',
 '<title>EMPARE V02 test</title>','<description>EMPARE European registry operator survey, questionnaire V02 (15 Dec 2026) – test build</description>',
 attrs({'language':'eng'}).rstrip()]
for spos,(sid,stitle,qs) in enumerate(S,1):
    out.append(f'<section>\n<title>{esc(stitle)}</title>\n'+attrs({'id':sid,'pos':spos}).rstrip())
    for k,qq in enumerate(qs,1): out.append(qxml(qq,k,k).rstrip())
    out.append('</section>')
out.append('<questionnaire>\n<title>Questionnaire</title>\n'+attrs({'id':'base','content':content,'goodbye':goodbye,'selection':1}).rstrip()+'\n</questionnaire>')
out.append('</surveyProject>')
open('/home/claude/sosci/EMPARE_V02_SoSci.xml','w',encoding='utf8').write('\n'.join(out)+'\n')
# id map check
for sid,_,qs in S:
    print(sid, ' '.join(f'{sid}{k:02d}={qq.desc.split()[0]}' for k,qq in enumerate(qs,1)))
