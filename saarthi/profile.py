from dataclasses import dataclass, asdict


@dataclass
class CitizenProfile:
    age: int = 30
    annual_income: float = 150000.0
    occupation: str = "other"  # farmer | laborer | salaried | self_employed | unemployed | student | other
    land_holding_acres: float = 0.0
    is_bpl: bool = False
    gender: str = "male"  # male | female | other
    is_widow: bool = False
    caste_category: str = "general"  # general | obc | sc | st
    has_disability: bool = False
    is_student: bool = False
    school_type: str = "none"  # govt | aided | private | none
    class_level: str = "none"  # none | school | 12th_pass | undergraduate_first_year | undergraduate | postgraduate
    house_type: str = "pucca"  # pucca | kutcha | landless
    is_income_tax_payee: bool = False
    is_government_employee: bool = False
    applying_for_marriage_assistance: bool = False
    state: str = "TN"

    def to_dict(self) -> dict:
        return asdict(self)
