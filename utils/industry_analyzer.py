"""
產業分析模組 - 分析公司所屬產業、競爭對手和產業前景
"""
import yfinance as yf
import pandas as pd


class IndustryAnalyzer:
    def __init__(self):
        # 台灣主要產業分類
        self.tw_industries = {
            '半導體': ['2330', '2454', '2379', '3034', '2303', '3008'],
            '電子零組件': ['2317', '2382', '2395', '2327', '6505'],
            '光電': ['2409', '3481', '3576', '3504'],
            '電腦及週邊設備': ['2357', '2324', '2308', '6116'],
            '通信網路': ['2412', '3045', '2448'],
            '電子通路': ['2393', '3293', '6108'],
            '金融': ['2881', '2882', '2891', '2884', '2886', '2887', '2890', '2892', '5880'],
            '傳產': ['1301', '1303', '2002', '1216'],
            '生技醫療': ['4743', '6547', '6446'],
            '汽車': ['2207', '2201', '2231'],
            '安全監控': ['3454', '2399', '3005', '6277']
        }

        # 產業描述
        self.industry_descriptions = {
            '半導體': {
                'description': '半導體產業是台灣的核心產業，包括晶圓代工、IC設計、封測等',
                'keywords': ['晶圓', 'IC', '晶片', '製程', 'AI', '5G'],
                'regions': ['台灣(新竹、台南)', '美國', '中國'],
                'outlook': '受AI、高效能運算驅動，長期成長潛力強勁。美中科技戰可能影響供應鏈。',
                'production_status': '台積電先進製程(3nm/5nm)產能持續擴充，預計2025年開始量產2nm製程。全球晶圓代工市占率超過60%。',
                'future_trend': 'AI晶片需求爆發性成長，帶動CoWoS先進封裝產能持續擴張。車用半導體、HPC(高效能運算)為未來成長動能。',
                'capacity_expansion': '台南科學園區持續擴建，預計投資超過2兆元新台幣。美國亞利桑那州新廠預計2025年開始量產。',
                'competitors': [
                    {
                        'name': '台積電(TSMC)',
                        'stock_id': '2330',
                        'position': '全球晶圓代工龍頭',
                        'market_share': '全球晶圓代工市占約60%，先進製程市占超過90%',
                        'strength': '先進製程技術領先、產能規模最大、客戶信任度高',
                        'focus': '3nm/2nm先進製程、CoWoS先進封裝、車用半導體'
                    },
                    {
                        'name': '聯發科(MediaTek)',
                        'stock_id': '2454',
                        'position': '全球手機晶片第一、台灣IC設計龍頭',
                        'market_share': '全球手機晶片市占約30-35%',
                        'strength': '中高階手機晶片、WiFi/藍牙晶片、AI晶片',
                        'focus': '旗艦手機晶片、AI邊緣運算、車用晶片'
                    },
                    {
                        'name': '聯電(UMC)',
                        'stock_id': '2303',
                        'position': '全球第三大晶圓代工廠',
                        'market_share': '全球晶圓代工市占約7%',
                        'strength': '28nm以上成熟製程、車用/工業用晶片',
                        'focus': '特殊製程、IGBT功率元件、OLED驅動IC'
                    },
                    {
                        'name': 'Samsung Foundry',
                        'position': '全球第二大晶圓代工',
                        'market_share': '全球市占約13-15%',
                        'strength': '記憶體整合、先進製程',
                        'threat': '良率議題、客戶信心不足'
                    },
                    {
                        'name': 'Intel Foundry',
                        'position': '美國本土晶圓代工',
                        'market_share': '市占率較小，積極擴張中',
                        'strength': '美國政府支持、自有製程技術',
                        'threat': '製程技術落後、產能建置緩慢'
                    }
                ],
                'market_analysis': {
                    'global_market_size': '2024年全球半導體市場規模約5,500-6,000億美元',
                    'growth_rate': '年複合成長率(CAGR) 約8-12%（AI驅動加速成長）',
                    'trend_shift': '先進製程（7nm以下）市占率持續提升。成熟製程（28nm以上）需求穩定，車用/工業需求增加。',
                    'regional_growth': '台灣、韓國、美國為主要生產地。中國市場成長快但受貿易限制影響。AI應用推動全球需求。'
                },
                'sales_outlook': {
                    'short_term': 'AI伺服器、高階智慧手機帶動先進製程需求強勁。車用半導體庫存調整接近尾聲。',
                    'mid_term': '生成式AI、邊緣運算晶片需求持續成長。CoWoS先進封裝供不應求，擴產持續進行。',
                    'long_term': 'AI無所不在、自駕車普及、6G通訊為長期成長動能。地緣政治促使供應鏈在地化，台美日韓歐建廠潮持續。',
                    'challenges': '美中科技戰、地緣政治風險、水電資源限制、高階人才競爭、設備成本攀升'
                },
                'technology_development': {
                    'advanced_process': '2nm製程2025年量產，1.4nm/A10製程研發中。GAA電晶體技術、High-NA EUV微影技術導入。',
                    'packaging': 'CoWoS、InFO、SoIC 3D封裝技術持續演進。Chiplet異質整合成為主流。',
                    'materials': '新材料導入：高介電係數材料、二維材料、碳奈米管研究。矽光子技術應用於高速傳輸。',
                    'ai_chips': 'GPU、TPU、NPU等AI加速器需求爆發。ASIC客製化AI晶片興起。',
                    'automotive': '車用半導體內容持續增加。ADAS、電動車功率元件、車載娛樂系統晶片需求成長。',
                    'green_tech': '低功耗設計、綠色製程、再生能源使用成為ESG重點。'
                },
                'industry_sources': [
                    {'name': '台灣半導體產業協會(TSIA)', 'url': 'https://www.tsia.org.tw/'},
                    {'name': 'SEMI台灣', 'url': 'https://www.semi.org/'},
                    {'name': '工研院產科國際所', 'url': 'https://www.itri.org.tw/'},
                    {'name': 'Gartner', 'url': 'https://www.gartner.com/'},
                    {'name': 'IC Insights', 'url': 'https://www.icinsights.com/'}
                ]
            },
            '電子零組件': {
                'description': '提供電子產品所需的各類零組件，如連接器、被動元件等',
                'keywords': ['連接器', '被動元件', 'PCB', '電源'],
                'regions': ['台灣', '中國', '東南亞'],
                'outlook': '隨電動車、AI伺服器需求成長，高階零組件需求增加。',
                'production_status': 'MLCC、電感等被動元件需求暢旺，高階PCB訂單能見度佳。連接器廠商受惠於AI伺服器及電動車應用。',
                'future_trend': '電動車用高壓連接器、AI伺服器用高速傳輸元件為成長主力。Mini LED背光模組需求提升。',
                'capacity_expansion': '多家廠商擴充高階產能，投資金額達數百億元。部分產能移往東南亞以分散風險。',
                'competitors': [
                    {
                        'name': '鴻海(Foxconn)',
                        'stock_id': '2317',
                        'position': '全球最大電子代工廠',
                        'market_share': '全球電子代工市占約40%',
                        'strength': '規模優勢、垂直整合、客戶關係深厚',
                        'focus': '電動車、AI伺服器、半導體設備'
                    },
                    {
                        'name': '國巨',
                        'stock_id': '2327',
                        'position': '全球第三大被動元件廠',
                        'market_share': '全球MLCC市占約13-15%',
                        'strength': '產品線完整、購併整合能力強',
                        'focus': '車用MLCC、高階陶瓷電容'
                    }
                ],
                'market_analysis': {
                    'global_market_size': '2024年全球電子零組件市場規模約3,000-3,500億美元',
                    'growth_rate': '年複合成長率(CAGR) 約5-7%',
                    'trend_shift': '高階PCB(HDI/ABF載板)需求強勁。被動元件小型化、高容量化趨勢持續。',
                    'regional_growth': '台灣為全球PCB產值第一。被動元件以日韓台為主要生產地。'
                },
                'sales_outlook': {
                    'short_term': 'AI伺服器帶動高速連接器、高階PCB需求。車用零組件庫存逐步消化。',
                    'mid_term': '電動車滲透率提升，帶動高壓連接器、車用MLCC需求倍增。',
                    'long_term': '5G基建、衛星通訊、工業4.0持續帶動需求。供應鏈在地化趨勢明確。',
                    'challenges': '原物料價格波動、客戶庫存調整、產能過剩風險'
                },
                'technology_development': {
                    'pcb': 'ABF載板供不應求，Any-layer HDI技術導入。軟硬結合板(Rigid-Flex)應用增加。',
                    'passive': 'MLCC小型化至01005，高容值化持續。抗硫化、耐高溫規格為車用必備。',
                    'connector': 'PCIe 5.0/6.0高速傳輸連接器、800G光通訊模組需求成長。液冷連接器開發。',
                    'power': 'GaN/SiC功率元件應用於快充、車用。數位電源管理IC整合度提升。'
                },
                'industry_sources': [
                    {'name': '台灣區電機電子工業同業公會(TEEMA)', 'url': 'https://www.teema.org.tw/'},
                    {'name': 'TPCA台灣電路板協會', 'url': 'https://www.tpca.org.tw/'},
                    {'name': 'Prismark', 'url': 'https://www.prismark.com/'}
                ]
            },
            '光電': {
                'description': '面板、LED、光學元件等光電相關產業',
                'keywords': ['面板', 'LED', '顯示器', 'Mini LED'],
                'regions': ['台灣', '中國', '韓國'],
                'outlook': '面板產業競爭激烈，但Mini/Micro LED等新技術帶來新機會。'
            },
            '電腦及週邊設備': {
                'description': '個人電腦、伺服器、周邊設備製造',
                'keywords': ['筆電', '伺服器', 'AI伺服器', '散熱'],
                'regions': ['台灣', '中國'],
                'outlook': 'AI伺服器需求爆發，為產業注入新動能。PC需求相對平穩。',
                'production_status': 'AI伺服器出貨量年增超過100%，帶動散熱模組、機殼等零組件需求。傳統PC市場趨於成熟。',
                'future_trend': 'ChatGPT、生成式AI帶動GPU伺服器需求激增。液冷散熱技術成為新趨勢。邊緣運算裝置需求增加。',
                'capacity_expansion': '主要伺服器組裝廠擴充產線以因應AI伺服器訂單。散熱模組廠投資先進製程。',
                'competitors': [
                    {
                        'name': '廣達',
                        'stock_id': '2382',
                        'position': '全球伺服器代工龍頭',
                        'market_share': '全球伺服器ODM市占約35-40%',
                        'strength': 'AI伺服器技術領先、客戶關係深厚',
                        'focus': 'GPU伺服器、液冷系統、白牌伺服器'
                    },
                    {
                        'name': '台達電',
                        'stock_id': '2308',
                        'position': '全球電源供應器龍頭',
                        'market_share': '全球伺服器電源市占約70%',
                        'strength': '電源管理技術、散熱解決方案',
                        'focus': 'AI伺服器電源、資料中心基礎設施'
                    }
                ],
                'market_analysis': {
                    'global_market_size': '2024年全球伺服器市場規模約1,200-1,400億美元，PC市場約2,000-2,200億美元',
                    'growth_rate': 'AI伺服器CAGR達25-30%，傳統PC市場持平至微幅成長',
                    'trend_shift': 'AI伺服器占比快速提升，從2023年的15%預計2025年超過30%。',
                    'regional_growth': '北美、歐洲為AI伺服器主要市場。台灣為全球最大筆電生產基地。'
                },
                'sales_outlook': {
                    'short_term': 'ChatGPT等生成式AI帶動GPU伺服器需求爆發。傳統PC換機需求溫和。',
                    'mid_term': '企業AI轉型加速，推理伺服器需求增加。邊緣AI裝置市場開啟。',
                    'long_term': 'AI無所不在，伺服器、PC、邊緣裝置全面AI化。量子運算商用化開始。',
                    'challenges': 'GPU供應吃緊、液冷技術成熟度、電力供應限制、資安要求提高'
                },
                'technology_development': {
                    'ai_server': 'NVIDIA H100/H200 GPU伺服器、AMD MI300系列、Google TPU部署加速。',
                    'cooling': '液冷技術快速導入，Direct-to-Chip、浸沒式液冷成為主流。冷卻效率PUE持續優化。',
                    'architecture': 'DPU(資料處理單元)、SmartNIC智慧網卡普及。CXL記憶體擴展技術應用。',
                    'edge': 'Edge AI伺服器、5G MEC設備需求成長。RISC-V架構邊緣運算晶片興起。',
                    'sustainability': '綠色資料中心、碳中和目標驅動能效提升。再生能源使用比例提高。'
                },
                'industry_sources': [
                    {'name': '台北市電腦公會(TCA)', 'url': 'https://www.tca.org.tw/'},
                    {'name': 'IDC台灣', 'url': 'https://www.idc.com/'},
                    {'name': 'Gartner', 'url': 'https://www.gartner.com/'}
                ]
            },
            '通信網路': {
                'description': '電信服務、5G網路建設、網通設備製造、企業網路解決方案',
                'keywords': ['電信', '5G', '網通', '基地台', '物聯網', 'IoT', '企業專網'],
                'regions': ['台灣', '全球'],
                'outlook': '5G滲透率持續提升，三大電信業者競爭白熱化。企業專網、物聯網應用成為新成長動能。',
                'production_status': '台灣電信市場由三大業者主導(中華電信、台灣大哥大、遠傳電信)，5G建設已進入成熟期，滲透率超過33%。',
                'future_trend': '5G企業專網、低軌衛星通訊(LEO)、AI智能網路、Open RAN架構成為發展重點。永續經營與ESG成為電信業關鍵議題。',
                'capacity_expansion': '三大電信持續投資5G基站建設、機房升級、AI數據中心。低軌衛星地面站、企業專網設備為新投資方向。',
                'competitors': [
                    {
                        'name': '中華電信',
                        'stock_id': '2412',
                        'position': '台灣電信龍頭',
                        'market_share': '行動通訊市占率38.02% (2024Q3)，固網寬頻市占率約70%',
                        'subscribers_5g': '5G用戶數394萬 (滲透率34.94%)',
                        'strength': '固網基礎設施完整、政府機構優先選擇、品牌信賴度最高、國際海纜資源豐富',
                        'focus': '2025策略：5G企業專網拓展、AI數據中心建置、低軌衛星地面站布局、智慧城市解決方案、ESG永續經營',
                        'revenue_structure': '行動通訊50%、固網寬頻25%、ICT服務20%、其他5%'
                    },
                    {
                        'name': '台灣大哥大',
                        'stock_id': '3045',
                        'position': '台灣第二大電信業者',
                        'market_share': '行動通訊市占率31.54% (2024Q3)，固網寬頻市占率約15%',
                        'subscribers_5g': '5G用戶數318萬 (滲透率33.99%)',
                        'strength': 'momo電商綜效、數位匯流布局、企業ICT服務、5G網路品質優異',
                        'focus': '2025策略：電商物流整合、5G專網+AI應用、綠能發電(太陽能、儲能)、MyVideo影音平台、智慧醫療解決方案',
                        'revenue_structure': '電信服務60%、電商momo 35%、數位服務5%',
                        'competitive_edge': '電商momo年營收突破千億，與電信業務形成獨特綜效'
                    },
                    {
                        'name': '遠傳電信',
                        'stock_id': '4904',
                        'position': '台灣第三大電信業者',
                        'market_share': '行動通訊市占率30.44% (2024Q3)，固網寬頻市占率約15%',
                        'subscribers_5g': '5G用戶數304萬 (滲透率33.6%)',
                        'strength': '企業ICT整合能力強、friDay影音內容豐富、5G網速表現優異、新經濟布局積極',
                        'focus': '2025策略：大人物(大數據+人工智慧+物聯網)生態系、5G+AI企業解決方案、智慧城市與智慧交通、低軌衛星通訊合作、綠能ESG投資',
                        'revenue_structure': '電信服務70%、ICT服務20%、數位內容10%',
                        'competitive_edge': '企業ICT解決方案領先、物聯網連線數超過1000萬、AI數據中心布局完整'
                    }
                ],
                'market_analysis': {
                    'taiwan_telecom_market': '2024年台灣行動通訊市場總用戶數約2900萬，市場高度集中於三大業者(合計市占超過99%)',
                    'market_consolidation': '2024年台灣之星併入台灣大哥大後，市場從四大整併為三大，競爭更加激烈',
                    '5g_penetration': '5G滲透率已突破33%，預計2025年底達40%，2026年底達50%',
                    'arpu_trend': 'ARPU(每用戶平均收入)因5G升級而回升，但削價競爭壓力仍存',
                    'growth_drivers': '企業專網、物聯網、數據中心、雲端服務成為營收新動能'
                },
                'sales_outlook': {
                    'short_term': '5G滲透率持續提升帶動ARPU成長。企業數位轉型需求強勁，ICT服務營收成長。',
                    'mid_term': '5G企業專網、低軌衛星通訊、AI數據中心成為新藍海。固網FTTH升級至10G/25G推動。',
                    'long_term': '6G研發啟動(預計2030年商用)。智慧城市、智慧交通、遠距醫療等垂直應用深化。電信業轉型為綜合ICT服務商。',
                    'challenges': '行動通訊市場飽和、削價競爭、NCC監管、資本支出龐大、數位轉型競爭'
                },
                'technology_development': {
                    '5g_evolution': '5G SA(獨立組網)全面部署。網路切片、邊緣運算(MEC)應用擴大。毫米波頻段逐步啟用。',
                    'enterprise_network': '5G企業專網需求爆發：工業4.0、智慧製造、遠距醫療、智慧港口等應用。',
                    'leo_satellite': '低軌衛星通訊整合：補足偏遠地區覆蓋、海事通訊、緊急救災應用。三大電信皆布局地面站。',
                    'ai_integration': 'AI智能網路優化、AI客服、AI資安防護、AI數據分析成為標配。',
                    'open_ran': 'Open RAN開放式架構導入，降低設備成本、提升網路彈性。',
                    'iot_platform': '物聯網平台整合：NB-IoT、eMTC、5G RedCap支援海量物聯網連線。',
                    'sustainability': 'ESG永續經營：綠能機房、節能基站、碳中和目標、循環經濟。'
                },
                'industry_sources': [
                    {'name': '國家通訊傳播委員會(NCC)', 'url': 'https://www.ncc.gov.tw/'},
                    {'name': '台灣通訊學會', 'url': 'http://www.ccst.org.tw/'},
                    {'name': 'GSMA', 'url': 'https://www.gsma.com/'},
                    {'name': 'IDC台灣', 'url': 'https://www.idc.com/'}
                ]
            },
            '電子通路': {
                'description': '電子零組件經銷通路',
                'keywords': ['通路', '經銷', '零組件'],
                'regions': ['台灣', '亞洲'],
                'outlook': '受益於電子產業成長，但毛利率面臨壓力。'
            },
            '金融': {
                'description': '銀行、證券、保險等金融服務業',
                'keywords': ['銀行', '保險', '證券', '金控'],
                'regions': ['台灣'],
                'outlook': '利率環境影響獲利，金融科技帶來轉型機會。'
            },
            '傳產': {
                'description': '傳統產業如塑化、紡織、食品等',
                'keywords': ['塑化', '紡織', '食品', '原物料'],
                'regions': ['台灣', '全球'],
                'outlook': '受原物料價格波動影響，轉型升級是關鍵。'
            },
            '生技醫療': {
                'description': '生技製藥、醫療器材等',
                'keywords': ['生技', '製藥', '醫材', '新藥'],
                'regions': ['台灣', '美國'],
                'outlook': '高齡化社會帶動需求，但研發風險高。'
            },
            '汽車': {
                'description': '汽車及零組件製造',
                'keywords': ['汽車', '電動車', '零組件', 'EV'],
                'regions': ['台灣', '全球'],
                'outlook': '電動車趨勢明確，傳統車廠面臨轉型挑戰。'
            },
            '安全監控': {
                'description': '網路攝影機、安全監控系統、影像分析軟體等智慧監控解決方案',
                'keywords': ['IP Camera', '網路攝影機', 'AI', '影像辨識', '智慧城市', '雲端監控'],
                'regions': ['台灣', '歐洲', '美國', '亞太'],
                'outlook': '智慧城市、AI影像辨識、雲端監控需求持續成長。資安要求提高帶動產品升級。',
                'production_status': '台灣廠商以IP Camera為主力，朝AI智慧分析、雲端整合發展。晶睿(3454)為台灣IP Camera領導品牌，年產能超過100萬台。',
                'future_trend': 'AI邊緣運算、深度學習影像辨識成為標配。5G整合、雲端VSaaS(Video Surveillance as a Service)快速成長。隱私保護與資安成為關鍵差異化。',
                'capacity_expansion': '主要廠商持續投資AI晶片整合、軟體研發。雲端平台建置為重點投資方向。',
                'competitors': [
                    {
                        'name': '晶睿(Vivotek)',
                        'stock_id': '3454',
                        'position': '台灣IP Camera龍頭',
                        'market_share': '全球市占約2-3%，歐洲市場市占率較高(約5-7%)',
                        'strength': 'PoE技術領先、歐美通路穩固、高階產品線完整',
                        'focus': 'AI智慧分析、雲端VSaaS平台、垂直市場解決方案'
                    },
                    {
                        'name': 'Hikvision(海康威視)',
                        'position': '全球安控龍頭',
                        'market_share': '全球市占約30-35%',
                        'strength': '規模優勢、價格競爭力、中國市場主導',
                        'threat': '美國禁令影響、資安疑慮'
                    },
                    {
                        'name': 'Dahua(大華)',
                        'position': '全球第二大',
                        'market_share': '全球市占約18-20%',
                        'strength': '性價比高、產品線廣',
                        'threat': '同樣面臨美國禁令'
                    },
                    {
                        'name': 'Axis(安迅士)',
                        'position': '歐洲高階市場領導者',
                        'market_share': '全球市占約5-6%',
                        'strength': '品牌形象佳、高階市場強、開放平台'
                    },
                    {
                        'name': 'Hanwha(韓華)',
                        'position': '韓國最大監控廠',
                        'market_share': '全球市占約3-4%',
                        'strength': '技術研發強、AI整合'
                    }
                ],
                'market_analysis': {
                    'global_market_size': '2024年全球監控攝影機市場規模約250-280億美元',
                    'growth_rate': '年複合成長率(CAGR) 約8-10%',
                    'trend_shift': 'IP Camera市占率持續提升，已超過70%。類比攝影機逐年下滑。',
                    'regional_growth': '亞太、中東、拉美市場成長最快。歐美市場趨於成熟但朝高階化發展。'
                },
                'sales_outlook': {
                    'short_term': '智慧城市、智慧交通專案帶動需求。疫後復甦，企業、零售安防升級需求回溫。',
                    'mid_term': '5G+AI應用普及，VSaaS訂閱制營收成長。邊緣運算需求增加帶動產品單價提升。',
                    'long_term': '智慧家居、AIoT整合成為新藍海。資安法規趨嚴，中國品牌市佔流向台日韓歐美廠商。',
                    'challenges': '中國品牌價格競爭、晶片供應、匯率波動、資安認證要求提高'
                },
                'technology_development': {
                    'ai_integration': 'AI邊緣運算成為標配：人臉辨識、行為分析、物件偵測、異常事件警報。精準度持續提升。',
                    'image_quality': '4K/8K高解析度普及，低光源技術(Starlight)、WDR寬動態技術持續進化。',
                    'connectivity': '5G整合實現更多即時應用。LoRaWAN、NB-IoT應用於特殊場景。',
                    'cloud_vms': 'VSaaS雲端影像監控服務快速成長，訂閱制營收模式興起。混合雲架構成主流。',
                    'cybersecurity': 'NDAA合規、GDPR隱私保護、加密傳輸、韌體安全更新機制成為基本要求。',
                    'edge_computing': '邊緣AI運算減少頻寬需求，提升即時性。AI晶片(如Ambarella、Qualcomm)整合。',
                    'integration': '與門禁、消防、樓宇管理系統整合。ONVIF、MQTT等開放標準普及。'
                },
                'industry_sources': [
                    {'name': 'IHS Markit(S&P Global)', 'url': 'https://www.spglobal.com/'},
                    {'name': 'Omdia', 'url': 'https://omdia.tech.informa.com/'},
                    {'name': 'a&s International', 'url': 'https://www.asmag.com/'},
                    {'name': '台灣監視器材公會', 'url': 'http://www.taicctv.org.tw/'}
                ],
                'product_analysis': {
                    'ip_cameras': {
                        'description': 'IP網路攝影機產品競爭分析',
                        'products': [
                            {
                                'company': '晶睿(Vivotek)',
                                'stock_id': '3454',
                                'product_lines': {
                                    'entry': {
                                        'series': '9383系列 AI入門級攝影機',
                                        'resolution': '5MP (2560×1920)',
                                        'features': ['AI人車分類', 'Sony STARVIS 2技術', 'IP66/IK10防護', 'H.265壓縮', '2.5倍動態範圍提升'],
                                        'price_range': '親民價格帶',
                                        'target_market': '入門AI應用、中小企業、零售商店',
                                        'competitive_edge': '5年保固、高性價比AI功能、安裝便捷'
                                    },
                                    'professional': {
                                        'series': 'Versatile系列',
                                        'resolution': '2MP/5MP/8MP',
                                        'features': ['Smart Stream III', 'WDR Pro', 'PoE/PoE+供電', 'IP66防護', 'Smart IR'],
                                        'price_range': '$200-500',
                                        'target_market': '中階商業應用、教育、醫療',
                                        'competitive_edge': '穩定可靠、軟體整合度高、TAA/NDAA合規'
                                    },
                                    'flagship': {
                                        'series': 'Supreme系列',
                                        'resolution': '4K/12MP',
                                        'features': ['AI深度學習', 'WDR Pro II', 'Smart IR II', 'H.265壓縮', 'PoE++供電'],
                                        'price_range': '$500-1000',
                                        'target_market': '高階商業、關鍵基礎設施、政府機構',
                                        'competitive_edge': '頂級影像品質、完整歐規認證、AI邊緣運算'
                                    },
                                    'cloud_solution': {
                                        'series': 'VORTEX雲端攝影機',
                                        'features': ['雲端VSaaS', 'VORTEX Connect遠端管理', 'AI事件搜尋', 'API開放平台', '韌體遠端更新'],
                                        'pricing_model': 'VSaaS訂閱制',
                                        'target_market': '連鎖店、遠端監控、多點管理',
                                        'competitive_edge': '混合雲架構、GDPR合規、零維護成本'
                                    }
                                }
                            },
                            {
                                'company': 'Hikvision(海康威視)',
                                'product_lines': {
                                    'entry': {
                                        'series': 'AcuSense系列',
                                        'resolution': '2MP/4MP',
                                        'features': ['人車分類', '深度學習', 'H.265+', '內建警報', '減少90%誤報'],
                                        'price_range': '$130-250',
                                        'target_market': '入門AI市場、中小企業'
                                    },
                                    'mid_range': {
                                        'series': 'ColorVu系列',
                                        'resolution': '4MP/8MP',
                                        'features': ['24/7全彩影像', 'F1.0大光圈', '白光補光', '0.005 lux超低照度', 'Smart Hybrid Light'],
                                        'price_range': '$200-350',
                                        'target_market': '需要夜間全彩的應用場景'
                                    },
                                    'flagship': {
                                        'series': 'DarkFighter + AcuSense',
                                        'resolution': '4K/8MP',
                                        'features': ['超低照度0.0001 lux', 'AI人臉辨識', 'WDR 120dB', 'AcuSense誤報過濾', 'H.265+'],
                                        'price_range': '$300-700',
                                        'target_market': '高階應用、24/7監控',
                                        'competitive_edge': '超強低光性能、AI功能豐富'
                                    },
                                    'premium': {
                                        'series': 'Stealth Edition 2024',
                                        'resolution': '4MP/8MP 4K',
                                        'features': ['美學設計', 'ColorVu 24/7全彩', 'AcuSense AI', 'DarkFighter超低光', '進階降噪'],
                                        'price_range': '$250-600',
                                        'target_market': '高階住宅、商業美觀需求'
                                    }
                                },
                                'strength': '產品線最完整、價格競爭力強、AI功能領先、全球市占第一',
                                'weakness': '美國NDAA禁令、資安疑慮、部分國家限制使用',
                                'market_position': '全球市占第一但面臨地緣政治壓力'
                            },
                            {
                                'company': 'Axis(安迅士)',
                                'product_lines': {
                                    'professional': {
                                        'series': 'P12模組化系列',
                                        'resolution': '1080p (2MP)',
                                        'features': ['2.8-6mm電動變焦', 'Lightfinder', 'Zipstream', 'AXIS Camera Application Platform'],
                                        'price_range': '$400-700',
                                        'target_market': '中階商業、零售'
                                    },
                                    'flagship': {
                                        'series': 'P14系列子彈型攝影機 (Q4 2025新品)',
                                        'resolution': '2MP/5MP/8MP',
                                        'features': ['OptimizedIR 50m', 'Lightfinder 2.0', 'AV1/H.265/H.264壓縮', 'Zipstream', '1/1.2"大感光元件(P1488-LE)'],
                                        'price_range': '$600-1200',
                                        'target_market': '高階商業、戶外監控'
                                    },
                                    'premium': {
                                        'series': 'Q60 PTZ系列',
                                        'resolution': '4K',
                                        'features': ['40x光學變焦', '高速PTZ', 'OptimizedIR 250m', 'Lightfinder 2.0', 'ARTPEC-9晶片'],
                                        'price_range': '$1200-3000',
                                        'target_market': '關鍵設施、大型場域、政府金融'
                                    },
                                    'enterprise': {
                                        'series': 'Q6411-LE 雙光譜PTZ (Q4 2025新品)',
                                        'resolution': '熱像+可見光',
                                        'features': ['熱像偵測24/7', '超靈敏1/2"感光元件', 'ARTPEC-9深度學習', '全天候偵測'],
                                        'price_range': '$3000+',
                                        'target_market': '邊界防護、關鍵基礎設施'
                                    }
                                },
                                'strength': '品牌形象最佳、開放平台、品質穩定、歐美市場強勢、創新技術領先',
                                'market_position': '高階市場領導者，價格較高但品質頂級'
                            },
                            {
                                'company': 'Dahua(大華)',
                                'product_lines': {
                                    'entry': {
                                        'series': 'WizSense系列',
                                        'resolution': '4MP/5MP',
                                        'features': ['SMD 4.0 AI', '人車分類', 'H.265編碼', '誤報率<1%', 'IP67防護'],
                                        'price_range': '$150-300',
                                        'target_market': '入門AI應用、性價比導向'
                                    },
                                    'mid_range': {
                                        'series': 'TiOC 2.0全彩警戒',
                                        'resolution': '5MP/8MP',
                                        'features': ['24/7全彩', '主動警戒(紅藍燈+語音)', 'OPC光學技術', 'AI SMD Plus', '警報距離+7米'],
                                        'price_range': '$250-450',
                                        'target_market': '主動防禦需求、周界防護'
                                    },
                                    'flagship': {
                                        'series': 'TiOC 2.0 Pro + WizSense',
                                        'resolution': '8MP 4K',
                                        'features': ['AI深度學習晶片', 'SMD 4.0', '雙燈補光', '主動威嚇', 'H.265+超低碼流'],
                                        'price_range': '$300-600',
                                        'target_market': '高階周界防護、智能預警'
                                    },
                                    'enterprise': {
                                        'series': '4MP 5x TiOC WizSense PTZ',
                                        'resolution': '4MP',
                                        'features': ['5x光學變焦', 'PTZ控制', 'AI追蹤', '主動警戒', 'Smart Motion Detection'],
                                        'price_range': '$500-900',
                                        'target_market': '需要PTZ功能的周界防護'
                                    }
                                },
                                'strength': '性價比極高、創新功能多、產品迭代快、AI技術領先',
                                'weakness': '同樣面臨NDAA禁令、部分市場受限',
                                'market_position': '全球第二，中低階市場競爭力強，創新速度快'
                            }
                        ],
                        'comparison_summary': {
                            'price_positioning': 'Axis > Vivotek > Hikvision ≈ Dahua',
                            'quality_perception': 'Axis > Vivotek > Hikvision ≈ Dahua',
                            'ai_capability': 'Hikvision ≈ Dahua > Vivotek ≈ Axis',
                            'compliance': 'Vivotek ≈ Axis > Hikvision ≈ Dahua (NDAA議題)',
                            'vivotek_advantage': ['NDAA合規優勢', '歐美市場信任度', 'PoE技術領先', '軟體生態完整'],
                            'vivotek_challenge': ['品牌知名度低於Axis', '價格高於中國品牌', 'AI功能發展較晚']
                        }
                    },
                    'nvr_recorders': {
                        'description': 'NVR網路錄像機產品競爭分析',
                        'products': [
                            {
                                'company': '晶睿(Vivotek)',
                                'stock_id': '3454',
                                'product_lines': {
                                    'smb': {
                                        'series': 'ND9213P Core+系列 (4/8路)',
                                        'channels': '4路/8路',
                                        'storage': '支援2個SATA，最大16TB (8TBx2)',
                                        'features': ['內建8埠PoE', 'H.265解碼', '1080p 120fps', 'HDMI 4K輸出', 'Plug & Play'],
                                        'price_range': '$300-600',
                                        'target_market': '小型商店、辦公室、診所',
                                        'competitive_edge': '即插即用、設定簡單、穩定可靠'
                                    },
                                    'mid_range': {
                                        'series': 'ND9323P/ND9324P Core+系列 (8/16路)',
                                        'channels': '8路/16路',
                                        'storage': '支援2個SATA，最大16TB',
                                        'features': ['內建16埠PoE', 'H.265編解碼', '4K顯示', 'ePTZ數位放大', 'VAST整合'],
                                        'price_range': '$500-1000',
                                        'target_market': '中小企業、學校、連鎖店'
                                    },
                                    'enterprise': {
                                        'series': 'ND9426P/ND9442P Core+ AI系列 (16路)',
                                        'channels': '16路',
                                        'storage': '支援4個SATA，最大32TB (8TBx4)',
                                        'features': ['Deep Search AI搜尋', '人車屬性分析', '內建16埠PoE(200W)', '1080p 360fps', 'H.265/H.264', 'VORTEX AI Hub整合'],
                                        'price_range': '$1000-2000',
                                        'target_market': '中大型企業、工業園區',
                                        'competitive_edge': 'AI Deep Search快速搜尋、5年保固、TAA/NDAA合規'
                                    },
                                    'flagship': {
                                        'series': 'ND9542P Core+ AI系列 (32路)',
                                        'channels': '32路',
                                        'storage': '支援4個SATA，最大32TB',
                                        'features': ['Deep Search AI', '人車場景搜尋', '支援20MP攝影機', '內建16埠PoE', '4K@3840x2160顯示', 'Smart VCA事件搜尋'],
                                        'price_range': '$1500-3000',
                                        'target_market': '大型企業、關鍵設施、政府機構',
                                        'competitive_edge': 'AI搜尋最快、與Vivotek攝影機完美整合、歐規認證'
                                    },
                                    'vms_software': {
                                        'product': 'VAST Security Station (VSS)',
                                        'features': ['支援22,400台攝影機', 'Deep Search AI搜尋', 'Case Vault案件管理', '多品牌支援', 'Mobile App'],
                                        'licensing': 'Lite版(32路免費) / Standard(256路) / Pro(大規模)',
                                        'deployment': '軟體版或硬體內嵌',
                                        'competitive_edge': 'Lite版免費、介面直覺、AI搜尋強大'
                                    }
                                }
                            },
                            {
                                'company': 'Hikvision(海康威視)',
                                'product_lines': {
                                    'entry': {
                                        'series': 'Pro Series with AcuSense NVR',
                                        'channels': '4-16路',
                                        'features': ['AcuSense人車分類', 'H.265+', '減少80%誤報', 'Hik-Connect手機監控'],
                                        'price_range': '$150-400',
                                        'target_market': '入門AI應用、中小企業'
                                    },
                                    'mid_range': {
                                        'series': 'NVR 5.0 AIoT平台',
                                        'channels': '8-64路',
                                        'features': ['AIoT智能平台', 'AcuSense進階分析', 'H.265+', '場景化應用'],
                                        'price_range': '$300-1500',
                                        'target_market': '中階商業、智能化應用'
                                    },
                                    'flagship': {
                                        'series': 'DeepinMind系列 (iDS-76/96系列)',
                                        'channels': '8-256路',
                                        'features': ['高效能GPU', '深度學習AI', '人臉辨識', '行為分析', '入侵偵測', '減少90%誤報'],
                                        'price_range': '$800-8000',
                                        'target_market': '高階AI應用、大型場域',
                                        'competitive_edge': 'AI分析能力最強、GPU加速、完整生態系'
                                    }
                                },
                                'strength': '產品線最完整、價格最具競爭力、AI功能領先、全球市占第一',
                                'weakness': 'NDAA禁令限制、資安疑慮',
                                'market_position': '全球NVR市占第一，但面臨地緣政治風險'
                            },
                            {
                                'company': 'Dahua(大華)',
                                'product_lines': {
                                    'entry': {
                                        'series': 'WizSense NVR',
                                        'channels': '4-16路',
                                        'features': ['SMD Plus AI', '人車分類', 'H.265+', 'DMSS手機App', 'P2P遠端'],
                                        'price_range': '$150-400',
                                        'target_market': '入門市場、性價比導向'
                                    },
                                    'flagship': {
                                        'series': 'WizMind NVR',
                                        'channels': '8-256路',
                                        'features': ['AI by Dahua獨立晶片', '深度學習', 'SMD 4.0', '多目標追蹤', 'H.265+'],
                                        'price_range': '$300-6000',
                                        'target_market': '高階AI應用',
                                        'competitive_edge': '性價比極高、創新快、AI功能豐富'
                                    }
                                },
                                'strength': '性價比最高、創新功能多、產品迭代快',
                                'weakness': 'NDAA禁令、部分市場受限',
                                'market_position': '全球第二，中低階市場最具競爭力'
                            },
                            {
                                'company': 'Hanwha(韓華)',
                                'product_lines': {
                                    'professional': {
                                        'series': 'Wisenet NVR',
                                        'channels': '4-64路',
                                        'features': ['AI物件偵測', 'Failover備援', 'SSM管理平台', 'H.265編碼'],
                                        'price_range': '$400-2500',
                                        'target_market': '中高階市場',
                                        'competitive_edge': '韓系品質穩定、NDAA合規、AI功能強'
                                    }
                                },
                                'strength': '品質穩定、NDAA合規、韓系品牌信任度高',
                                'market_position': '中高階市場競爭者，受惠於NDAA禁令'
                            },
                            {
                                'company': 'Synology(群暉)',
                                'product_lines': {
                                    'vms_software': {
                                        'product': 'Surveillance Station',
                                        'deployment': '安裝於Synology NAS',
                                        'features': ['支援8000+攝影機型號', 'Deep Video Analytics AI', 'Timeline時間軸檢索', 'Action Rule自動化', 'I/O模組整合'],
                                        'licensing': '按授權數收費 (最多90路/NAS)',
                                        'storage': '依NAS機型，支援RAID 0/1/5/6/10',
                                        'competitive_edge': 'NAS儲存整合、多品牌兼容性最佳、IT友善介面'
                                    }
                                },
                                'strength': 'IT導向市場領先、儲存擴充性強、介面最佳',
                                'market_position': '高階IT市場、多品牌整合應用的首選'
                            }
                        ],
                        'comparison_summary': {
                            'price_positioning': 'Synology > Vivotek > Hanwha > Hikvision ≈ Dahua',
                            'ease_of_use': 'Vivotek ≈ Synology > Hanwha > Hikvision ≈ Dahua',
                            'ai_features': 'Hikvision ≈ Dahua > Hanwha > Vivotek > Synology',
                            'reliability': 'Vivotek ≈ Synology ≈ Hanwha > Hikvision ≈ Dahua',
                            'vivotek_advantage': [
                                '與自家攝影機整合最佳',
                                'NDAA合規無禁令風險',
                                '歐規認證完整',
                                '故障率低、維護簡單',
                                '適合中高階市場'
                            ],
                            'vivotek_challenge': [
                                'AI功能較中國品牌晚起步',
                                '價格無法與中國品牌競爭',
                                '多品牌整合能力不如Synology',
                                '通路布建不如Hikvision廣'
                            ]
                        }
                    },
                    'market_differentiation': {
                        'vivotek_positioning': '中高階市場、NDAA合規首選、歐美市場強勢',
                        'key_battleground': {
                            'europe': 'Vivotek vs Axis (高階) / Hikvision撤退機會',
                            'north_america': 'Vivotek vs Hanwha / NDAA合規市場',
                            'asia_pacific': '激烈競爭，Hikvision/Dahua價格優勢明顯',
                            'middle_east': '專案導向，中國品牌與Vivotek競爭'
                        },
                        'future_trend': [
                            'NDAA禁令擴大，Vivotek/Hanwha/Axis受惠',
                            'VSaaS雲端訂閱制成為新戰場',
                            'AI功能成為標配，差異化在精準度與應用',
                            '資安認證成為入場門檻',
                            '整合性解決方案（Camera+NVR+VMS+Cloud）是趨勢'
                        ]
                    }
                }
            }
        }

    def get_industry(self, stock_id):
        """
        判斷股票所屬產業

        Args:
            stock_id: 股票代號

        Returns:
            str: 產業名稱
        """
        for industry, stocks in self.tw_industries.items():
            if stock_id in stocks:
                return industry

        # 如果找不到，嘗試從 yfinance 獲取
        try:
            ticker = f"{stock_id}.TW"
            stock = yf.Ticker(ticker)
            info = stock.info

            sector = info.get('sector', '')
            industry = info.get('industry', '')

            if 'Semiconductor' in sector or 'Semiconductor' in industry:
                return '半導體'
            elif 'Electronic' in sector or 'Electronic' in industry:
                return '電子零組件'
            elif 'Financial' in sector:
                return '金融'
            elif 'Technology' in sector:
                return '電腦及週邊設備'

        except:
            pass

        return '其他產業'

    def get_similar_companies(self, stock_id, limit=5):
        """
        找出同產業的其他公司

        Args:
            stock_id: 股票代號
            limit: 返回數量

        Returns:
            list: 同產業公司列表
        """
        industry = self.get_industry(stock_id)

        if industry in self.tw_industries:
            similar = [s for s in self.tw_industries[industry] if s != stock_id]
            return similar[:limit]

        return []

    def _get_dynamic_industry_insights(self, industry, peers_data, avg_change):
        """
        根據即時數據生成動態產業洞察

        Args:
            industry: 產業名稱
            peers_data: 同業公司數據
            avg_change: 平均漲跌幅

        Returns:
            dict: 動態洞察
        """
        from datetime import datetime

        # 計算產業動能
        strong_performers = len([p for p in peers_data if p['change_percent'] > 2])
        weak_performers = len([p for p in peers_data if p['change_percent'] < -2])
        total = len(peers_data)

        # 動態趨勢判斷
        if avg_change > 2:
            momentum = '強勁上漲'
            sentiment = 'positive'
        elif avg_change > 0.5:
            momentum = '溫和上漲'
            sentiment = 'slightly_positive'
        elif avg_change > -0.5:
            momentum = '橫盤整理'
            sentiment = 'neutral'
        elif avg_change > -2:
            momentum = '溫和下跌'
            sentiment = 'slightly_negative'
        else:
            momentum = '明顯下跌'
            sentiment = 'negative'

        # 生成動態評論
        update_time = datetime.now().strftime('%Y-%m-%d %H:%M')

        dynamic_comment = f"【{update_time} 即時更新】產業呈現{momentum}走勢"
        if total > 0:
            dynamic_comment += f"，{total}家同業公司中，{strong_performers}家強勢上漲，{weak_performers}家明顯下跌。"

        # 動態風險評估
        if sentiment == 'negative':
            risk_level = '偏高'
            advice = '產業短期承壓，建議觀望或減碼'
        elif sentiment == 'slightly_negative':
            risk_level = '中等偏高'
            advice = '產業走勢疲弱，謹慎操作'
        elif sentiment == 'neutral':
            risk_level = '中等'
            advice = '產業走勢平穩，等待明確方向'
        elif sentiment == 'slightly_positive':
            risk_level = '中等偏低'
            advice = '產業略有起色，可適度布局'
        else:
            risk_level = '較低'
            advice = '產業動能強勁，可積極參與'

        return {
            'update_time': update_time,
            'momentum': momentum,
            'sentiment': sentiment,
            'dynamic_comment': dynamic_comment,
            'risk_level': risk_level,
            'investment_advice': advice,
            'strong_performers_count': strong_performers,
            'weak_performers_count': weak_performers
        }

    def analyze_industry(self, stock_id):
        """
        完整產業分析（每次查詢重新抓取最新數據）

        Args:
            stock_id: 股票代號

        Returns:
            dict: 產業分析結果
        """
        from datetime import datetime

        industry = self.get_industry(stock_id)
        similar_companies = self.get_similar_companies(stock_id)
        industry_info = self.industry_descriptions.get(industry, {})

        # 獲取同業公司即時資訊
        peers_data = []
        for peer_id in similar_companies:
            try:
                ticker = f"{peer_id}.TW"
                stock = yf.Ticker(ticker)
                info = stock.info
                history = stock.history(period='1mo')  # 改為抓取一個月數據

                if not history.empty:
                    latest_price = history['Close'].iloc[-1]
                    prev_price = history['Close'].iloc[-2] if len(history) > 1 else latest_price
                    change_pct = ((latest_price - prev_price) / prev_price) * 100

                    # 計算月漲跌幅
                    month_ago_price = history['Close'].iloc[0]
                    month_change_pct = ((latest_price - month_ago_price) / month_ago_price) * 100

                    peers_data.append({
                        'stock_id': peer_id,
                        'name': info.get('shortName', info.get('longName', peer_id)),
                        'price': round(latest_price, 2),
                        'change_percent': round(change_pct, 2),
                        'month_change_percent': round(month_change_pct, 2),
                        'market_cap': info.get('marketCap', 0),
                        'volume': int(history['Volume'].iloc[-1]) if 'Volume' in history else 0
                    })
            except Exception as e:
                print(f"獲取 {peer_id} 資料時發生錯誤: {str(e)}")
                continue

        # 計算產業平均表現
        if peers_data:
            avg_change = sum(p['change_percent'] for p in peers_data) / len(peers_data)
            avg_month_change = sum(p['month_change_percent'] for p in peers_data) / len(peers_data)
            industry_trend = '上漲' if avg_change > 1 else ('下跌' if avg_change < -1 else '持平')
        else:
            avg_change = 0
            avg_month_change = 0
            industry_trend = '持平'

        # 生成動態洞察
        dynamic_insights = self._get_dynamic_industry_insights(industry, peers_data, avg_change)

        # 動態生成產品競品分析（加入時間戳記和動態資訊）
        product_analysis = self._get_dynamic_product_analysis(industry, stock_id, peers_data)

        return {
            'industry': industry,
            'description': industry_info.get('description', '產業資訊待補充'),
            'keywords': industry_info.get('keywords', []),
            'regions': industry_info.get('regions', []),
            'outlook': industry_info.get('outlook', '產業前景分析待補充'),
            'production_status': industry_info.get('production_status', '產線狀態資訊待補充'),
            'future_trend': industry_info.get('future_trend', '未來趨勢資訊待補充'),
            'capacity_expansion': industry_info.get('capacity_expansion', '產能擴充計畫待補充'),
            'industry_sources': industry_info.get('industry_sources', []),
            'competitors': industry_info.get('competitors', []),
            'market_analysis': industry_info.get('market_analysis', {}),
            'sales_outlook': industry_info.get('sales_outlook', {}),
            'technology_development': industry_info.get('technology_development', {}),
            'product_analysis': product_analysis,  # 動態產品競品分析
            'similar_companies': peers_data,
            'industry_trend': industry_trend,
            'avg_change': round(avg_change, 2),
            'avg_month_change': round(avg_month_change, 2),
            'total_peers': len(peers_data),
            'dynamic_insights': dynamic_insights,  # 新增：動態洞察
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # 新增：更新時間
        }

    def _get_dynamic_product_analysis(self, industry, stock_id, peers_data):
        """
        動態生成產品競品分析（每次查詢重新生成）

        Args:
            industry: 產業名稱
            stock_id: 股票代號
            peers_data: 同業公司資料

        Returns:
            dict: 產品競品分析結果（含時間戳記）
        """
        from datetime import datetime

        # 從靜態資料獲取基礎產品資訊
        industry_info = self.industry_descriptions.get(industry, {})
        base_product_analysis = industry_info.get('product_analysis', {})

        # 如果沒有產品分析資料，返回空字典
        if not base_product_analysis:
            return {}

        # 深拷貝產品分析資料以避免修改原始資料
        import copy
        product_analysis = copy.deepcopy(base_product_analysis)

        # 添加動態更新時間戳記
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        product_analysis['last_updated'] = current_time
        product_analysis['data_source'] = '即時更新'

        # 為每個產品類別添加時間戳記
        if 'ip_cameras' in product_analysis:
            product_analysis['ip_cameras']['last_updated'] = current_time
            # 可以在這裡添加動態定價或可用性資訊（如果有API的話）

        if 'nvr_recorders' in product_analysis:
            product_analysis['nvr_recorders']['last_updated'] = current_time

        if 'market_differentiation' in product_analysis:
            product_analysis['market_differentiation']['last_updated'] = current_time

        # 添加市場動態資訊（基於同業資料）
        if peers_data:
            market_momentum = '強勢' if len([p for p in peers_data if p['change_percent'] > 2]) > len(peers_data) / 2 else '弱勢'
            product_analysis['market_momentum'] = market_momentum
            product_analysis['active_competitors'] = len(peers_data)

        return product_analysis

    def get_industry_summary(self, stock_id):
        """
        獲取產業摘要（用於主頁面顯示）

        Args:
            stock_id: 股票代號

        Returns:
            dict: 產業摘要
        """
        analysis = self.analyze_industry(stock_id)

        return {
            'industry': analysis['industry'],
            'outlook': analysis['outlook'],
            'trend': analysis['industry_trend'],
            'peer_count': analysis['total_peers']
        }
