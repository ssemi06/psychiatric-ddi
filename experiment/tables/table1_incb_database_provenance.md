# Table 1. INCB identity audit and multi-database provenance

## 1a. Databases queried

Databases attempted: **22** | returned usable data: **22** | unavailable: **0** (none) | total rows retained: **249581**

> BindingDB recovered via official REST endpoint (https://bindingdb.org/rest/getLigandsByUniprots, cutoff <= 10,000 nM) across all 10 target UniProt accessions (78,738 target-level ligand affinity rows retained; 22/22 databases usable) after the legacy axis2 SOAP bridge returned HTTP 404. Compound-level pChEMBL scoring edges in pair_convergence_scores.csv remain anchored to ChEMBL REST (5,407 rows) + PubChem BioAssay (64 rows), while BindingDB REST provides independent target-level affinity coverage.

| database | endpoint_url | version | query_date | row_count | relative_path | status |
|---|---|---|---|---|---|---|
| PubChem (PUG REST) + INCB Yellow/Green List | https://pubchem.ncbi.nlm.nih.gov/rest/pug/ | INCB Yellow 65th / Green 36th; Stage-0 Option 2 generic_name; PubChem live | 2026-12-14 | 64 | data/processed/compound_registry.csv | ok |
| INCB exclusion & identity audit | local workbook + INCB PDFs | Yellow 65th / Green 36th | 2026-12-14 | 14 | data/processed/excluded_incb_audit.csv | ok |
| UniProt | https://rest.uniprot.org/uniprotkb/search | UniProtKB (reviewed, Homo sapiens 9606) | 2026-12-14 | 63 | data/processed/uniprot_hgnc_map.csv | ok |
| PubChem BioAssay | https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/assaysummary/JSON | live PUG REST | 2026-12-14 | 64 | data/processed/pubchem_bioassay.csv | ok |
| ChEMBL | https://www.ebi.ac.uk/chembl/api/data/activity | ChEMBL REST (live) | 2026-12-14 | 5407 | data/processed/chembl_activities.csv | ok |
| BindingDB | https://bindingdb.org/rest/getLigandsByUniprots | BindingDB REST (/rest/getLigandsByUniprots) | 2026-12-14 | 78738 | data/processed/bindingdb_assays.csv | ok |
| CTD (Comparative Toxicogenomics Database) | https://ctdbase.org/tools/batchQuery.go | CTD batch query (curated chemical-gene interactions) | 2026-12-14 | 34623 | data/processed/ctd_chemical_gene.csv | ok |
| AOP-Wiki | https://aopwiki.org/downloads/ | official TSV snapshot (aop_ke_mie_ao / aop_ke_ker / aop_ke_ec) | 2026-12-14 | 10389 | data/processed/aop_wiki_network.csv | ok |
| LINCS L1000 (CD signatures) | https://maayanlab.cloud/Enrichr/geneSetLibrary?libraryName=LINCS_L1000_Chem_Pert_up/down | LINCS L1000 Chem Pert up/down signature libraries (Ma'ayan lab) | 2026-12-14 | 116 | data/processed/lincs_signatures.csv | ok |
| STRING | https://string-db.org/api/json/network | STRING v12 API | 2026-12-14 | 198 | data/processed/string_ppi_edges.csv | ok |
| KEGG | https://rest.kegg.jp/link/pathway/hsa | KEGG REST (hsa) | 2026-12-14 | 754 | data/processed/kegg_reactome_pathways.csv | ok |
| Reactome | https://reactome.org/ContentService/data/mapping/UniProt/{acc}/pathways | Reactome ContentService | 2026-12-14 | 307 | data/processed/kegg_reactome_pathways.csv | ok |
| ClinPGx (PharmGKB) | https://api.clinpgx.org/v1/data/clinicalAnnotation | ClinPGx REST (PharmGKB successor) | 2026-12-14 | 1007 | data/processed/clinpgx_annotations.csv | ok |
| Open Targets Platform | https://api.platform.opentargets.org/api/v4/graphql | Open Targets GraphQL v4 | 2026-12-14 | 11931 | data/processed/opentargets_psych_genes.csv | ok |
| ClinicalTrials.gov | https://clinicaltrials.gov/api/v2/studies | CTG API v2 | 2026-12-14 | 695 | data/processed/clinicaltrials_matches.csv | ok |
| openFDA FAERS | https://api.fda.gov/drug/event.json | openFDA drug/event (live index) | 2026-12-14 | 98 | data/processed/openfda_faers_signals.csv | ok |
| GTEx v8 | https://gtexportal.org/api/v2/expression/medianGeneExpression | GTEx v8 (gencode v26, GRCh38) | 2026-12-14 | 441 | data/processed/gtex_tissue_tpm.csv | ok |
| DailyMed | https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json | DailyMed REST v2 | 2026-12-14 | 64 | data/processed/pubmed_dailymed_evidence.csv | ok |
| PubMed (NCBI E-utilities) | https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi | E-utilities live | 2026-12-14 | 9038 | data/processed/pubmed_dailymed_evidence.csv | ok |
| GEO (NCBI Gene Expression Omnibus) | https://ftp.ncbi.nlm.nih.gov/geo/datasets/ | curated GDS full SOFT | 2026-12-14 | 95184 | data/processed/geo_neurotox_deg.csv | ok |
| MyGene.info | https://mygene.info/v3/query | MyGene.info v3 (homologene) | 2026-12-14 | 359 | data/processed/mygene_ortholog_map.csv | ok |

## 1b. Verified INCB controlled substances (50 of 64 pool compounds)

| pool_group | ids_code | schedule | inn | cas_incb | pdf_page | pubchem_cid | inchikey | lookup_grade | salt_note | query_date |
|---|---|---|---|---|---|---|---|---|---|---|
| INCB Yellow | NA 014 | Schedule I | ALFENTANIL | 71195-58-9 | 3 | 51263 | IDBPHNDTYPBSNI-UHFFFAOYSA-N | High (CAS) | free base registered; clinical salt: hydrochloride (ChEMBL CHEMBL1200531 / PubChem CID 64761) | 2026-12-14 |
| INCB Yellow | NC 004 | Schedule I | COCAINE | 50-36-2 | 4 | 446220 | ZPUCINDJVBIVPJ-LJISPDSOSA-N | High (CAS) | free base registered; clinical salt: hydrochloride | 2026-12-14 |
| INCB Yellow | ND 016 | Schedule I | DIPHENOXYLATE | 915-30-0 | 4 | 13505 | HYPPXZBJBPSRLK-UHFFFAOYSA-N | High (CAS) | clinical salt: hydrochloride (co-formulated with atropine) | 2026-12-14 |
| INCB Yellow | NE 007 | Schedule I | ETORPHINE | 14521-96-1 | 4 | 644209 | CAHCBJPUTCKATP-FAWZKKEFSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Yellow | NF 001 | Schedule I | FENTANYL | 437-38-7 | 5 | 3345 | PJMPHNIQZUBGLI-UHFFFAOYSA-N | High (CAS) | clinical salt: citrate | 2026-12-14 |
| INCB Yellow | NH 002 | Schedule I | HYDROCODONE | 125-29-1 | 5 | 5284569 | LLPOLZWFYMWNKH-CMKMFDCUSA-N | High (CAS) | clinical salt: bitartrate | 2026-12-14 |
| INCB Yellow | NH 004 | Schedule I | HYDROMORPHONE | 466-99-9 | 5 | 5284570 | WVLOADHCBXTIJK-YNHQPCIGSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Yellow | NL 007 | Schedule I | LEVORPHANOL | 77-07-6 | 5 | 5359272 | JAQUASYNZVUNQP-USXIJHARSA-N | High (CAS) | clinical salt: tartrate | 2026-12-14 |
| INCB Yellow | NM 002 | Schedule I | METHADONE | 76-99-3 | 5 | 4095 | USSIQXCVUWKGNF-UHFFFAOYSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Yellow | NM 009 | Schedule I | MORPHINE | 57-27-2 | 5 | 5288826 | BQJCRHHNABKAKU-KBQPJGBKSA-N | High (CAS) | clinical salt: sulfate/hydrochloride | 2026-12-14 |
| INCB Yellow | NO 002 | Schedule I | OXYCODONE | 76-42-6 | 6 | 5284603 | BRUQQQPBMZOVGD-XFKAJCMBSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Yellow | NO 003 | Schedule I | OXYMORPHONE | 76-41-5 | 6 | 5284604 | UQCNKQCJZOAFTQ-ISWURRPUSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Yellow | NP 001 | Schedule I | PETHIDINE | 57-42-1 | 6 | 4058 | XADCESSVHJOZHK-UHFFFAOYSA-N | High (CAS) | clinical salt: hydrochloride (meperidine) | 2026-12-14 |
| INCB Yellow | NS 001 | Schedule I | SUFENTANIL | 56030-54-7 | 7 | 41693 | GGCSSNBKKAUURC-UHFFFAOYSA-N | High (CAS) | clinical salt: citrate | 2026-12-14 |
| INCB Yellow | NC 005 | Schedule II | CODEINE | 76-57-3 | 9 | 5284371 | OROGSEYTTFOCAN-DNJOTXNNSA-N | High (CAS) | clinical salt: phosphate/sulfate | 2026-12-14 |
| INCB Yellow | ND 004 | Schedule II | DEXTROPROPOXYPHENE | 469-62-5 | 9 | 10100 | XLMALTXPSGQGBX-GCJKJVERSA-N | High (CAS) | clinical salt: napsylate/hydrochloride | 2026-12-14 |
| INCB Yellow | NE 005 | Schedule II | ETHYLMORPHINE | 76-58-4 | 9 | 5359271 | OGDVEMNWJVYAJL-LEPYJNQMSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Green | PM 011 | Schedule I | MDMA | nan | 5 | 1615 | SHXWCVYOXRDMCX-UHFFFAOYSA-N | Medium (이름) | free base; INCB lists no CAS -> name-grade lookup | 2026-12-14 |
| INCB Green | PA 003 | Schedule II | AMFETAMINE | 300-62-9 | 6 | 3007 | KWTSXDURSIMDCE-UHFFFAOYSA-N | High (CAS) | clinical salt: sulfate | 2026-12-14 |
| INCB Green | PD 002 | Schedule II | DEXAMFETAMINE | 51-64-9 | 6 | 5826 | KWTSXDURSIMDCE-QMMMGPOBSA-N | High (CAS) | clinical salt: sulfate | 2026-12-14 |
| INCB Green | PD 010 | Schedule II | DRONABINOL | 1972-08-3 | 6 | 16078 | CYQFCXCEBYINGO-IAGOWNOFSA-N | High (CAS) | INCB entry: delta-9-tetrahydrocannabinol and its stereochemical variants; CAS 1972-08-3 | 2026-12-14 |
| INCB Green | PG 002 | Schedule II | SODIUM OXYBATE | 591-81-1 | 7 | 10413 | SJZRECIVHVDYJC-UHFFFAOYSA-N | High (CAS) | registered as the free acid; clinical product is the sodium salt (sodium oxybate) | 2026-12-14 |
| INCB Green | PL 007 | Schedule II | LEVMETAMFETAMINE | 33817-09-3 | 7 | 36604 | MYWUZJCMWCOHBA-SECBINFHSA-N | High (CAS) | free base / clinical nasal decongestant | 2026-12-14 |
| INCB Green | PM 005 | Schedule II | METAMFETAMINE | 537-46-2 | 7 | 10836 | MYWUZJCMWCOHBA-VIFPVBQESA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Green | PM 007 | Schedule II | METHYLPHENIDATE | 113-45-1 | 7 | 4158 | DUGOZIWVEXMGBE-UHFFFAOYSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Green | PM 015 | Schedule II | METAMFETAMINE RACEMATE | 7632-10-2 | 7 | 1206 | MYWUZJCMWCOHBA-UHFFFAOYSA-N | High (CAS) | free base / racemate | 2026-12-14 |
| INCB Green | PS 001 | Schedule II | SECOBARBITAL | 76-73-3 | 8 | 5193 | KQPKPCNLIDLUMF-UHFFFAOYSA-N | High (CAS) | clinical salt: sodium | 2026-12-14 |
| INCB Green | PB 006 | Schedule III | BUPRENORPHINE | 52485-79-7 | 9 | 644073 | RMRJXGBAOAMLHD-IHFGGWKQSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Green | PP 014 | Schedule III | PENTAZOCINE | 359-83-1 | 9 | 441278 | VOKSWYLNZZRQPF-GDIGMMSISA-N | High (CAS) | clinical salt: hydrochloride/lactate | 2026-12-14 |
| INCB Green | PA 001 | Schedule IV | AMFEPRAMONE | 134-80-5 | 10 | 91442 | ICFXZZFWRWNZMA-UHFFFAOYSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Green | PA 004 | Schedule IV | ALPRAZOLAM | 28981-97-7 | 10 | 2118 | VREFGVBLTWBCJP-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PB 002 | Schedule IV | BENZFETAMINE | 156-08-1 | 10 | 5311017 | YXKTVDFXDRQTKV-HNNXBMFYSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Green | PC 018 | Schedule IV | CARISOPRODOL | 78-44-4 | 10 | 2576 | OFZCIYFFPZCNJE-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PC 003 | Schedule IV | CHLORDIAZEPOXIDE | 58-25-3 | 10 | 2712 | BUCORZSTKDOEKQ-UHFFFAOYSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Green | PC 004 | Schedule IV | CLOBAZAM | 22316-47-8 | 10 | 2789 | CXOXHMZGEKVPMT-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PC 005 | Schedule IV | CLONAZEPAM | 1622-61-3 | 10 | 2802 | DGBIGWXXNGSACT-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PD 006 | Schedule IV | DIAZEPAM | 439-14-5 | 10 | 3016 | AAOVKJBEBIDNHE-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PE 003 | Schedule IV | ESTAZOLAM | 29975-16-4 | 10 | 3261 | CDCHDCWJMGXXRH-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PF 003 | Schedule IV | FLURAZEPAM | 17617-23-1 | 10 | 3393 | SAADBVWGJQAEFS-UHFFFAOYSA-N | High (CAS) | clinical salt: dihydrochloride | 2026-12-14 |
| INCB Green | PL 004 | Schedule IV | LORAZEPAM | 846-49-1 | 11 | 3958 | DIWRORZWFLOCLC-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PM 003 | Schedule IV | MEPROBAMATE | 57-53-4 | 11 | 4064 | NPPQSCRMBWNHMW-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PM 008 | Schedule IV | METHYLPHENOBARBITAL | 115-38-8 | 11 | 8271 | ALARQZQTBTVLJV-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PM 016 | Schedule IV | MIDAZOLAM | 59467-70-8 | 11 | 4192 | DDLIGBOFAVUZHB-UHFFFAOYSA-N | High (CAS) | clinical salt: hydrochloride/maleate | 2026-12-14 |
| INCB Green | PO 001 | Schedule IV | OXAZEPAM | 604-75-1 | 11 | 4616 | ADIMAYPTOBDMTL-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PP 008 | Schedule IV | PHENOBARBITAL | 50-06-6 | 11 | 4763 | DDBREPKUVSBGFI-UHFFFAOYSA-N | High (CAS) | free base / sodium salt | 2026-12-14 |
| INCB Green | PP 009 | Schedule IV | PHENTERMINE | 122-09-8 | 11 | 4771 | DHHVAGZRUROJKS-UHFFFAOYSA-N | High (CAS) | clinical salt: hydrochloride | 2026-12-14 |
| INCB Green | PP 024 | Schedule IV | PHENAZEPAM | 51753-57-2 | 12 | 40113 | CGMJQQJSWIRRRL-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PT 003 | Schedule IV | TEMAZEPAM | 846-50-4 | 12 | 5391 | SEQDDYPDSLOBDC-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PT 005 | Schedule IV | TRIAZOLAM | 28911-01-5 | 12 | 5556 | JOFWLTCLBGQGBO-UHFFFAOYSA-N | High (CAS) | free base | 2026-12-14 |
| INCB Green | PZ 002 | Schedule IV | ZOLPIDEM | 82626-48-0 | 12 | 5732 | ZAFYATHCZYHLPB-UHFFFAOYSA-N | High (CAS) | clinical salt: tartrate | 2026-12-14 |

## 1c. Excluded / trap-audited INCB entries

| ids_code | list | entry | provisional_identifier | decision | reason | query_date |
|---|---|---|---|---|---|---|
| PM 017 | Green | 4-METHYLAMINOREX | provisional CID 92196 | EXCLUDED | cis stereochemistry not confirmed in INCB entry; 1:1 structural mapping unsafe | 2026-12-14 |
| PT 002 | Green | TETRAHYDROCANNABINOL | provisional CID 16078 | EXCLUDED | entry covers multiple isomers; no unique structure | 2026-12-14 |
| NC 001 | Yellow | CANNABIS / CANNABIS RESIN (NC 001, NC 008) | nan | EXCLUDED | plant material / mixture, not a single chemical entity | 2026-12-14 |
| NC 003 | Yellow | COCA LEAF | nan | EXCLUDED | plant material / mixture | 2026-12-14 |
| NO 001 | Yellow | OPIUM | nan | EXCLUDED | plant-derived mixture | 2026-12-14 |
| NC 020 | Yellow | CONCENTRATE OF POPPY STRAW | nan | EXCLUDED | process mixture | 2026-12-14 |
| NC 020-NC 065 | Yellow | CPS statistical codes | nan | EXCLUDED | INCB statistical reporting codes, not chemical entities | 2026-12-14 |
| NX 010-NX 040 | Yellow | NX statistical codes | nan | EXCLUDED | INCB statistical reporting codes, not chemical entities | 2026-12-14 |
| abbrev | Green | DMA | CID 62787 | NAME-TRAP | abbreviation; resolve by full chemical name only (2,5-dimethoxyamfetamine) | 2026-12-14 |
| abbrev | Green | DOC | CID 542036 | NAME-TRAP | abbreviation; resolve by full chemical name only | 2026-12-14 |
| abbrev | Green | PMA | CID 31721 | NAME-TRAP | abbreviation; resolve by full chemical name only (p-methoxyamfetamine) | 2026-12-14 |
| PC 016 | Green | CLONAZOLAM | CAS typo | TYPO-CORRECTED | INCB PDF prints CAS 33887-0-4; correct CAS is 33887-02-4 | 2026-12-14 |
| CTD-trap | nan | Duloxetine | MeSH D000068736 | QUERY-RULE | CTD stores salt names (Duloxetine Hydrochloride); query by MeSH/CAS, never raw name | 2026-12-14 |
| PubMed-trap | nan | clinical trial counting | nan | QUERY-RULE | inspect abstracts; exclude in-silico simulations mis-indexed as RCTs | 2026-12-14 |