from fastapi import FastAPI
from pydantic import BaseModel
import math

app = FastAPI(title="原神伤害计算器API", version="1.0.0")

# 数据模型定义
class DamageRequest(BaseModel):
    base_atk: float  # 基础攻击力
    bonus_atk: float  # 额外攻击力
    skill_ratio: float  # 技能倍率
    dmg_bonus: float  # 伤害加成
    other_bonus: float  # 其他增伤
    crit_rate: float  # 暴击率
    crit_dmg: float  # 暴击伤害
    reaction_multiplier: float  # 反应乘区
    independent_multiplier: float  # 独立乘区
    enemy_resistance: float  # 敌人抗性
    def_ignore: float  # 防御无视

class DamageResponse(BaseModel):
    base_damage: float
    damage_with_bonus: float
    damage_with_crit: float
    final_damage: float
    total_atk: float
    total_bonus: float
    crit_multiplier: float
    res_multiplier: float
    def_multiplier: float

class ReactionRequest(BaseModel):
    em: float  # 元素精通
    base_reaction_multiplier: float  # 基础反应倍率

class ReactionResponse(BaseModel):
    reaction_bonus: float
    total_reaction_multiplier: float

# 根目录访问
@app.get("/")
async def root():
    return {"message": "原神伤害计算器API服务已启动", "docs": "/docs"}

# 伤害计算接口
@app.post("/calculate_damage", response_model=DamageResponse)
async def calculate_damage(request: DamageRequest):
    # 计算攻击力
    total_atk = request.base_atk + request.bonus_atk
    
    # 计算增伤区域
    total_bonus = 1 + request.dmg_bonus + request.other_bonus
    
    # 计算暴击区域
    crit_multiplier = 1 + request.crit_rate * request.crit_dmg
    
    # 计算抗性区域
    res_multiplier = 1 - request.enemy_resistance if request.enemy_resistance < 0.75 else 1 / (4 * request.enemy_resistance + 1)
    
    # 计算防御区域
    def_multiplier = 1 - request.def_ignore
    
    # 计算伤害
    base_damage = total_atk * request.skill_ratio
    damage_with_bonus = base_damage * total_bonus
    damage_with_crit = damage_with_bonus * crit_multiplier
    final_damage = damage_with_crit * request.reaction_multiplier * request.independent_multiplier * res_multiplier * def_multiplier
    
    return DamageResponse(
        base_damage=base_damage,
        damage_with_bonus=damage_with_bonus,
        damage_with_crit=damage_with_crit,
        final_damage=final_damage,
        total_atk=total_atk,
        total_bonus=total_bonus,
        crit_multiplier=crit_multiplier,
        res_multiplier=res_multiplier,
        def_multiplier=def_multiplier
    )

# 元素反应计算接口
@app.post("/calculate_reaction", response_model=ReactionResponse)
async def calculate_reaction(request: ReactionRequest):
    # 计算反应系数
    reaction_bonus = 2.78 * request.em / (request.em + 1400)
    total_reaction_multiplier = request.base_reaction_multiplier * (1 + reaction_bonus)
    
    return ReactionResponse(
        reaction_bonus=reaction_bonus,
        total_reaction_multiplier=total_reaction_multiplier
    )

# 健康检查接口
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)