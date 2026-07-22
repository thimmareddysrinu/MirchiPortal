from typing import List,TypedDict
from pydantic import BaseModel,Field
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph,END

class VarietyItem(BaseModel):
    name :str 
    local_name:str|None=None
    code:str |None=None
    variety_type:str="dried"
    heat_level:str|None=None
    scoville_min :str |None=None
    scoville_max:str|None=None
    color:str |None=None
    
    primary_growing_region :str |None=None
    aliases:List[str]=Field(default_factory=list)
    
class VarietyList(BaseModel):
    varieties:List[VarietyItem]

class PipelineState(TypedDict):
    raw_varieties:List[dict]  
    saved_count:int
    skipped_count:int
    errors:list[str]
llm = ChatOllama(model='llama3.2:latest', temperature=0)

structure_llm=llm.with_structured_output(VarietyList)  


def fetch_pipeline(state:PipelineState)->PipelineState:
    """Ask the LLM for a structured list of known Indian chilli varieties."""
    # raw_varieties_seed = [
    # # --- 1. ANDHRA PRADESH & TELANGANA (THE CHILLY CAPITAL) ---
    # {"name": "Guntur Sannam S4", "local_name": "Guntur Sannam", "code": "GNT-S4", "variety_type": "dried", "heat_level": "hot", "scoville_min": "15,000-30,000", "color": "deep red", "primary_growing_region": "Guntur, AP", "aliases": ["Sannam S4", "334", "LCA-334"]},
    # {"name": "Teja S17", "local_name": "Teja Mirchi", "code": "GNT-TJ17", "variety_type": "dried", "heat_level": "extra_hot", "scoville_min": "50,000-100,000", "color": "sharp red", "primary_growing_region": "Khammam, Telangana", "aliases": ["S17", "Teja"]},
    # {"name": "Byadgi Kaddi", "local_name": "Kaddi", "code": "BDG-KD", "variety_type": "dried", "heat_level": "mild", "scoville_min": "10,000-15,000", "color": "deep wrinkled crimson", "primary_growing_region": "Kurnool, AP", "aliases": ["Kaddi"]},
    # {"name": "Warangal Chappatta", "local_name": "Tomato Mirchi", "code": "WGL-CP", "variety_type": "dried", "heat_level": "mild", "scoville_min": "5,000-10,000", "color": "dark blood red", "primary_growing_region": "Warangal, Telangana", "aliases": ["Chappatta", "Tomato Chilli"]},
    # {"name": "Hindpur Chilli", "local_name": "Hindupur Mirchi", "code": "HND-PL", "variety_type": "fresh", "heat_level": "medium", "scoville_min": "20,000-35,000", "color": "bright green", "primary_growing_region": "Anantapur, AP", "aliases": ["Hindupur Green"]},
    # {"name": "Tadepallil Chilli", "local_name": "Tadepalli Mirchi", "code": "TDP-PL", "variety_type": "fresh", "heat_level": "mild", "scoville_min": "8,000-12,000", "color": "yellowish green", "primary_growing_region": "Guntur, AP", "aliases": ["Tadepalli Green"]},
    # {"name": "Khammam Wonder Hot", "local_name": "Wonder Hot", "code": "KHM-WH", "variety_type": "dried", "heat_level": "hot", "scoville_min": "30,000-45,000", "color": "fiery red", "primary_growing_region": "Khammam, Telangana", "aliases": ["Wonder Hot"]},
    # {"name": "LCA 201", "local_name": "LCA-201", "code": "GNT-201", "variety_type": "dried", "heat_level": "hot", "scoville_min": "25,000-40,000", "color": "bright orange-red", "primary_growing_region": "Guntur, AP", "aliases": ["LCA201"]},
    # {"name": "LCA 355", "local_name": "LCA-355", "code": "GNT-355", "variety_type": "dried", "heat_level": "extra_hot", "scoville_min": "40,000-65,000", "color": "dark red", "primary_growing_region": "Prakasam, AP", "aliases": ["LCA355"]},
    # {"name": "Ankur 222", "local_name": "Ankur Mirchi", "code": "WGL-AK", "variety_type": "dried", "heat_level": "medium", "scoville_min": "18,000-28,000", "color": "light red", "primary_growing_region": "Warangal, Telangana", "aliases": ["Ankur"]},
    # {"name": "Indam 5", "local_name": "Indam Mirchi", "code": "GNT-IND", "variety_type": "fresh", "heat_level": "medium", "scoville_min": "15,000-25,000", "color": "dark green", "primary_growing_region": "Guntur, AP", "aliases": ["Indam"]},
    # {"name": "Guntur 105", "local_name": "105 Mirchi", "code": "GNT-105", "variety_type": "dried", "heat_level": "hot", "scoville_min": "30,000-50,000", "color": "deep glossy red", "primary_growing_region": "Guntur, AP", "aliases": ["GNT-105"]},

    # # --- 2. KARNATAKA & TAMIL NADU ---
    # {"name": "Byadgi Dabbi", "local_name": "Dabbi Mirchi", "code": "KTK-DB", "variety_type": "dried", "heat_level": "mild", "scoville_min": "8,000-12,000", "color": "deep reddish crimson", "primary_growing_region": "Haveri, Karnataka", "aliases": ["Dabbi", "Byadagi Dabbi"]},
    # {"name": "Ramnad Mundu", "local_name": "Gundu Mirchi", "code": "TN-MND", "variety_type": "dried", "heat_level": "medium", "scoville_min": "15,000-25,000", "color": "shiny dark red round", "primary_growing_region": "Ramanathapuram, TN", "aliases": ["Mundu", "Gundu", "Boria"]},
    # {"name": "Sankeshwari", "local_name": "Sankeshwar Mirchi", "code": "KTK-SK", "variety_type": "dried", "heat_level": "extra_hot", "scoville_min": "60,000-90,000", "color": "orange-red", "primary_growing_region": "Belagavi, Karnataka", "aliases": ["Sankeshwari Red"]},
    # {"name": "Sattur Chilli", "local_name": "Sattur Mirchi", "code": "TN-STR", "variety_type": "fresh", "heat_level": "medium", "scoville_min": "20,000-30,000", "color": "parrish green", "primary_growing_region": "Virudhunagar, TN", "aliases": ["Sattur Green"]},
    # {"name": "Chamarajanagar Sannam", "local_name": "CR Nagar Chilli", "code": "KTK-CR", "variety_type": "dried", "heat_level": "hot", "scoville_min": "25,000-35,000", "color": "bright red", "primary_growing_region": "Chamarajanagar, KTK", "aliases": ["CR Sannam"]},
    # {"name": "Sanyasi Chilli", "local_name": "Sanyasi Mirch", "code": "TN-SYN", "variety_type": "dried", "heat_level": "mild", "scoville_min": "7,000-11,000", "color": "yellowish red", "primary_growing_region": "Coimbatore, TN", "aliases": ["Sanyasi"]},
    # {"name": "Ballari Wrinkle", "local_name": "Bellary Chilli", "code": "KTK-BL", "variety_type": "dried", "heat_level": "medium", "scoville_min": "12,000-22,000", "color": "wrinkled pale red", "primary_growing_region": "Ballari, Karnataka", "aliases": ["Ballari Red"]},
    # {"name": "Palladam Green", "local_name": "Palladam Chilli", "code": "TN-PAL", "variety_type": "fresh", "heat_level": "hot", "scoville_min": "30,000-40,000", "color": "slender dark green", "primary_growing_region": "Tiruppur, TN", "aliases": ["Palladam"]},
    # {"name": "Devanur Chilli", "local_name": "Devanur Local", "code": "KTK-DV", "variety_type": "dried", "heat_level": "medium", "scoville_min": "15,000-25,000", "color": "medium red", "primary_growing_region": "Tumakuru, Karnataka", "aliases": ["Devanur"]},
    # {"name": "Paramakudi Round", "local_name": "Kudi Mirchi", "code": "TN-PKD", "variety_type": "dried", "heat_level": "medium", "scoville_min": "18,000-26,000", "color": "dull red ball", "primary_growing_region": "Paramakudi, TN", "aliases": ["Paramakudi Gundu"]},

    # # --- 3. MAHARASHTRA, GOA & GUJARAT ---
    # {"name": "Jwala Chilli", "local_name": "Hari Mirch", "code": "GJ-JW", "variety_type": "fresh", "heat_level": "hot", "scoville_min": "30,000-50,000", "color": "light green", "primary_growing_region": "Mehsana, Gujarat", "aliases": ["Pusa Jwala", "Green Jwala"]},
    # {"name": "Bhavnagri Long", "local_name": "Bhavnagri Mirchi", "code": "GJ-BHV", "variety_type": "fresh", "heat_level": "mild", "scoville_min": "1,000-3,000", "color": "thick light green", "primary_growing_region": "Bhavnagar, Gujarat", "aliases": ["Bhavnagri", "Stuffing Chilli"]},
    # {"name": "Reshampatti", "local_name": "Reshampatto", "code": "MH-RP", "variety_type": "powder", "heat_level": "medium", "scoville_min": "15,000-25,000", "color": "bright maroon", "primary_growing_region": "Nagpur, Maharashtra", "aliases": ["Reshampatty", "Patty Mirch"]},
    # {"name": "Sangli Sannam", "local_name": "Sangli Mirchi", "code": "MH-SG", "variety_type": "dried", "heat_level": "hot", "scoville_min": "22,000-35,000", "color": "bright glossy red", "primary_growing_region": "Sangli, Maharashtra", "aliases": ["Sangli Local"]},
    # {"name": "Khola Chilli", "local_name": "Canacona Chilli", "code": "GOA-KH", "variety_type": "dried", "heat_level": "mild", "scoville_min": "5,000-9,000", "color": "brilliant red", "primary_growing_region": "Khola, Goa", "aliases": ["Khola Local", "Canacona"]},
    # {"name": "Ellachipur Sannam", "local_name": "Achalpur Mirch", "code": "MH-EL", "variety_type": "dried", "heat_level": "hot", "scoville_min": "30,000-45,000", "color": "deep crimson", "primary_growing_region": "Amravati, Maharashtra", "aliases": ["Ellachipur"]},
    # {"name": "Nadiad Hari Mirch", "local_name": "Nadiadi Chilli", "code": "GJ-ND", "variety_type": "fresh", "heat_level": "extra_hot", "scoville_min": "45,000-60,000", "color": "dark green slender", "primary_growing_region": "Kheda, Gujarat", "aliases": ["Nadiad Green"]},
    # {"name": "Malkapur Chilli", "local_name": "Malkapuri", "code": "MH-MK", "variety_type": "dried", "heat_level": "medium", "scoville_min": "18,000-26,000", "color": "brownish red", "primary_growing_region": "Buldhana, Maharashtra", "aliases": ["Malkapur"]},
    # {"name": "Taradi Chilli", "local_name": "Taradi local", "code": "GOA-TR", "variety_type": "fresh", "heat_level": "medium", "scoville_min": "12,000-18,000", "color": "reddish green", "primary_growing_region": "Ponda, Goa", "aliases": ["Taradi"]},
    # {"name": "Talala Goti", "local_name": "Goti Mirchi", "code": "GJ-TL", "variety_type": "dried", "heat_level": "medium", "scoville_min": "14,000-22,000", "color": "round reddish orange", "primary_growing_region": "Gir Somnath, Gujarat", "aliases": ["Talala Round"]},

    # # --- 4. NORTH & NORTH-WEST INDIA (PUNJAB, RAJASTHAN, KASHMIR) ---
    # {"name": "Kashmiri Mirch Long", "local_name": "Kashmiri Lal Mirch", "code": "JK-KSM", "variety_type": "dried", "heat_level": "mild", "scoville_min": "1,000-5,000", "color": "vibrant crimson red", "primary_growing_region": "Anantnag, J&K", "aliases": ["Kashmiri Chilli", "Kashmiri"]},
    # {"name": "Mathania Mirch", "local_name": "Marwari Mirch", "code": "RJ-MTN", "variety_type": "dried", "heat_level": "hot", "scoville_min": "35,000-50,000", "color": "sharp scarlet red", "primary_growing_region": "Jodhpur, Rajasthan", "aliases": ["Mathania", "Laal Maas Chilli"]},
    # {"name": "Longi Chilli", "local_name": "Longi Mirch", "code": "RJ-LNG", "variety_type": "fresh", "heat_level": "extra_hot", "scoville_min": "50,000-80,000", "color": "tiny yellow-green", "primary_growing_region": "Bikaner, Rajasthan", "aliases": ["Longi", "Bikneri Bird Eye"]},
    # {"name": "Pusa Sadabahar", "local_name": "Sadabahar", "code": "DL-PS", "variety_type": "fresh", "heat_level": "hot", "scoville_min": "30,000-45,000", "color": "erect dark green", "primary_growing_region": "Delhi/NCR", "aliases": ["Sadabahar"]},]

    prompt=(
        # "first add these item as my varieties in {raw_varieties_seed}as my varieties and after follow below rules "
        "List the major Indian chilli (mirchi) varieties traded in mandis, "
        "especially from Andhra Pradesh and Telangana and all over india also mention growing region as mention state for each also(e.g. Guntur Sannam, "
        "Teja, Byadgi). For each, include: name, local/regional name, any "
        "known trade codes, heat level, approximate Scoville range, color, "
        "primary growing region, and common aliases used in mandi listings. "
        "Return only real, well-documented varieties."
        "heat_level:options like mild,medium,hot,extra_hot."
        "variety_type:options like dried,fresh,powder."
        "Scoville min:mention lowest level and highest is for scoville max heat of mirchi level "
        "and add below raw_varieties seeds in to tables this are important varieties so mention in th"
        "add them into models also please based on the data i given above "

    )

    result=structure_llm.invoke(prompt)
    state["raw_varieties"]=[v.model_dump() for v in result.varieties]
    return state

def save_pipeline(state: PipelineState) -> PipelineState:
    from ....varieties.models import MirchiVariety
    saved, skipped, errors = 0, 0, []
    
    for item in state['raw_varieties']:
        try:
            # 1. Extract raw Scoville values from the item
            raw_min = item.get("scoville_min")
            raw_max = item.get("scoville_max")
            
            s_min = None
            s_max = None
            
            # 2. Check if scoville_min contains a range string like '50,000-60,000'
           # Change this section inside your loop:
            if raw_min and isinstance(raw_min, str) and '-' in raw_min:
             clean_str = raw_min.replace(',', '').replace(' ', '')
             parts = clean_str.split('-')
             try:
               s_min = int(parts[0])  # <-- Added [0] for the first number
               s_max = int(parts[1])  # <-- Added [1] for the second number
             except (ValueError, IndexError, TypeError): # <-- Added TypeError just in case
              pass

            else:
                # Fallback to standard integer parsing if they are separate values or plain numbers
                try:
                    if raw_min is not None:
                        s_min = int(str(raw_min).replace(',', '').replace(' ', ''))
                    if raw_max is not None:
                        s_max = int(str(raw_max).replace(',', '').replace(' ', ''))
                except ValueError:
                    pass

            # 3. Use the cleaned integer values in get_or_create
            obj, created = MirchiVariety.objects.get_or_create(
                name=item['name'],
                defaults={
                    "local_name": item.get("local_name"),
                    "code": item.get("code"),
                    "variety_type": item.get("variety_type") or "dried",
                    "heat_level": item.get("heat_level"),
                    "scoville_min": s_min,  # Cleaned plain integer (e.g., 50000)
                    "scoville_max": s_max,  # Cleaned plain integer (e.g., 60000)
                    "color": item.get("color"),
                    "primary_growing_region": item.get("primary_growing_region"),
                    "aliases": item.get("aliases", []),
                },
            )
            if created:
                saved += 1
            else:
                skipped += 1    
        except Exception as e:
            errors.append(f"{item.get('name', 'UNKNOWN')}: {str(e)}")

    state["saved_count"] = saved
    state["skipped_count"] = skipped
    state["errors"] = errors
    return state
      
def bulid_varietygarph():
    graph=StateGraph(PipelineState)
    graph.add_node("fetch_pipeline",fetch_pipeline)
    graph.add_node("save_pipeline",save_pipeline)
    graph.set_entry_point("fetch_pipeline")
    graph.add_edge("fetch_pipeline","save_pipeline")
    graph.add_edge("save_pipeline",END)
    return graph.compile()