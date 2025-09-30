import streamlit as st
import pandas as pd
import httpx
import numpy as np

# 设置页面配置
st.set_page_config(
    page_title="原神伤害计算器",
    page_icon="⚔️",
    layout="wide"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        color: #1E88E5;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        color: #0D47A1;
        border-bottom: 2px solid #1E88E5;
        padding-bottom: 0.5rem;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: #f0f8ff;
        border-radius: 10px;
        padding: 1rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .info-box {
        background-color: #e3f2fd;
        border-left: 5px solid #1E88E5;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #e8f5e9;
        border-left: 5px solid #4caf50;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3e0;
        border-left: 5px solid #ff9800;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #ffebee;
        border-left: 5px solid #f44336;
        padding: 1rem;
        margin: 1rem 0;
    }
    .tab-style {
        font-weight: bold;
        color: #1E88E5;
    }
</style>
""", unsafe_allow_html=True)

# API基础URL
api_base_url = "http://127.0.0.1:8000"

# 页面标题
st.markdown("<h1 class='main-header'>⚔️ 原神伤害计算器</h1>", unsafe_allow_html=True)
st.markdown("---")

# API配置
with st.expander("API配置"):
    col1, col2 = st.columns(2)
    with col1:
        api_base_url = st.text_input("API基础URL", value="http://127.0.0.1:8000")
        use_local_api = st.checkbox("使用本地API", value=True)
        
        if use_local_api:
            api_base_url = "http://127.0.0.1:8000"
    
    with col2:
        # API状态检查
        try:
            with httpx.Client() as client:
                response = client.get(f"{api_base_url}/health")
                if response.status_code == 200:
                    st.success("API服务正常运行")
                else:
                    st.error(f"API服务异常: {response.status_code}")
        except Exception as e:
            st.error(f"无法连接到API服务: {e}")

# API状态检查
with st.expander("API状态检查"):
    try:
        with httpx.Client() as client:
            response = client.get(f"{api_base_url}/health")
            if response.status_code == 200:
                st.success("API服务正常运行")
                st.json(response.json())
            else:
                st.error(f"API服务异常: {response.status_code}")
    except Exception as e:
        st.error(f"无法连接到API服务: {e}")
        
# 伤害计算公式说明
with st.expander("伤害计算公式说明"):
    st.latex(r"""
    \text{伤害} = \left[ (\text{攻击力} \times \text{技能倍率}) \times (1 + \text{增伤区}) \times \text{暴击区} + \text{独立乘区} \right] \times \text{抗性区} \times \text{防御区} \times \text{反应区}
    """)
    st.markdown("""
直伤：(基础伤害区) × (爆伤区) × (增伤区) × (抗性区) × (防御区)
- 基础伤害区：(倍率*(攻击/防御/生命)) + 基础伤害加成
- 爆伤区：(1 + 爆伤) = 暴击伤害
- 抗性区：if x<0.75: return 1-x  else: return 1 / (4 * x + 1)
- 防御区：(角色等级+100)/(角色等级+100 + 怪物等级+100)
    """)


# 使用说明

st.markdown("<h2 class='sub-header'>使用说明</h2>", unsafe_allow_html=True)
st.markdown("""
<div class='info-box'>
    <ol>
        <li><strong>角色面板</strong>：在此标签页中设置角色的基础属性、额外属性和敌人属性</li>
        <li><strong>伤害计算</strong>：切换到此标签页，点击"⚔️ 计算伤害"按钮获取详细伤害结果</li>
        <li><strong>元素反应</strong>：在此标签页中分析元素精通对反应伤害的收益</li>
        <li><strong>架构说明</strong>：此版本采用前后端分离架构，前端通过API调用后端计算服务</li>
    </ol>
</div>
""", unsafe_allow_html=True)


st.markdown("---")
# 使用标签页组织界面
tab1, tab2, tab3 = st.tabs(["角色面板", "伤害计算", "元素反应"])

# 初始化session_state变量
if 'em' not in st.session_state:
    st.session_state.em = 100
if 'base_reaction_multiplier' not in st.session_state:
    st.session_state.base_reaction_multiplier = 1.5

# 角色面板标签页
with tab1:
    st.markdown("<h2 class='sub-header'>角色面板设置</h2>", unsafe_allow_html=True)
    
    # 创建三列布局
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 基础属性")
        base_atk = st.number_input("基础攻击力", value=800, min_value=0, max_value=5000, key="base_atk", help="角色的基础攻击力")
        bonus_atk = st.number_input("额外攻击力", value=1000, min_value=0, max_value=10000, key="bonus_atk", help="装备、天赋等提供的额外攻击力")
        skill_ratio = st.number_input("技能倍率(%)", value=100.0, min_value=0.0, max_value=1000.0, step=10.0, key="skill_ratio", help="技能的基础倍率") / 100
        
        st.markdown("#### 暴击属性")
        crit_rate = st.number_input("暴击率(%)", value=50.0, min_value=0.0, max_value=100.0, key="crit_rate", help="角色的暴击率") / 100
        crit_dmg = st.number_input("暴击伤害(%)", value=100.0, min_value=0.0, max_value=500.0, key="crit_dmg", help="角色的暴击伤害") / 100
    
    with col2:
        st.markdown("#### 增伤区域")
        dmg_bonus = st.number_input("元素/物理伤害加成(%)", value=40.0, min_value=0.0, max_value=500.0, key="dmg_bonus", help="元素伤害加成或物理伤害加成") / 100
        other_bonus = st.number_input("其他增伤(%)", value=0.0, min_value=0.0, max_value=500.0, key="other_bonus", help="其他来源的伤害加成") / 100
        
        st.markdown("#### 乘区设置")
        # 移除固定的反应乘区设置，因为现在会动态计算
        independent_multiplier = st.number_input("独立乘区", value=1.0, min_value=1.0, max_value=10.0, step=0.1, key="independent_multiplier", help="其他独立乘区（如武器特效等）")
        
    with col3:
        st.markdown("#### 敌人属性")
        enemy_resistance = st.number_input("敌人抗性(%)", value=10.0, min_value=0.0, max_value=100.0, key="enemy_resistance", help="敌人的元素或物理抗性") / 100
        def_ignore = st.number_input("防御无视(%)", value=0.0, min_value=0.0, max_value=100.0, key="def_ignore", help="防御无视比例") / 100
        
        # 显示当前角色面板的总攻击力
        total_atk = base_atk + bonus_atk
        st.markdown("#### 面板总览")
        st.metric("总攻击力", f"{total_atk:.0f}")
        st.metric("技能倍率", f"{skill_ratio*100:.1f}%")
        st.metric("暴击期望", f"{(1 + crit_rate * crit_dmg)*100:.1f}%")

# 伤害计算标签页
with tab2:
    st.markdown("<h2 class='sub-header'>伤害计算</h2>", unsafe_allow_html=True)
    
    # 计算按钮
    if st.button("⚔️ 计算伤害", type="primary", use_container_width=True):
        with st.spinner("正在计算伤害..."):
            # 获取元素反应参数
            em = st.session_state.get('em', 100)
            base_reaction_multiplier = st.session_state.get('base_reaction_multiplier', 1.5)
            
            # 先计算反应乘区
            reaction_req = {
                "em": em,
                "base_reaction_multiplier": base_reaction_multiplier
            }
            
            try:
                with httpx.Client() as client:
                    reaction_response = client.post(f"{api_base_url}/calculate_reaction", json=reaction_req)
                    reaction_response.raise_for_status()
                    reaction_result = reaction_response.json()
                    calculated_reaction_multiplier = reaction_result["total_reaction_multiplier"]
            except Exception as e:
                st.error(f"计算反应乘区时出错: {e}")
                calculated_reaction_multiplier = 1.0  # 出错时使用默认值
            
            # 准备伤害计算请求数据
            damage_data = {
                "base_atk": base_atk,
                "bonus_atk": bonus_atk,
                "skill_ratio": skill_ratio,
                "dmg_bonus": dmg_bonus,
                "other_bonus": other_bonus,
                "crit_rate": crit_rate,
                "crit_dmg": crit_dmg,
                "reaction_multiplier": calculated_reaction_multiplier,
                "independent_multiplier": independent_multiplier,
                "enemy_resistance": enemy_resistance,
                "def_ignore": def_ignore
            }
            
            try:
                # 发送请求到后端API
                with httpx.Client() as client:
                    response = client.post(f"{api_base_url}/calculate_damage", json=damage_data)
                    response.raise_for_status()
                    result = response.json()
                
                # 显示计算结果
                st.markdown("### 📊 计算结果")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### 伤害乘区")
                    # 使用卡片样式显示主要属性
                    st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
                    st.metric("总攻击力", f"{result['total_atk']:.0f}")
                    st.metric("技能倍率", f"{skill_ratio*100:.1f}%")
                    st.metric("总增伤", f"{(result['total_bonus']-1)*100:.1f}%")
                    st.metric("暴击乘区", f"{result['crit_multiplier']:.2f}")
                    st.metric("反应乘区", f"{calculated_reaction_multiplier:.2f}")
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    # 显示敌人属性
                    st.markdown("#### 敌人属性")
                    st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
                    st.metric("抗性乘区", f"{result['res_multiplier']:.2f}")
                    st.metric("防御乘区", f"{result['def_multiplier']:.2f}")
                    st.markdown("</div>", unsafe_allow_html=True)
                
                with col2:
                    st.markdown("#### 伤害流程")
                    # 创建伤害结果的DataFrame
                    damage_results = {
                        "基础伤害": result["base_damage"],
                        "增伤后": result["damage_with_bonus"],
                        "暴击后": result["damage_with_crit"],
                        "最终伤害": result["final_damage"]
                    }
                    
                    damage_df = pd.DataFrame({
                        "伤害阶段": list(damage_results.keys()),
                        "伤害值": list(damage_results.values())
                    })
                    st.dataframe(damage_df.style.format({"伤害值": "{:.0f}"}), use_container_width=True, height=200)
                    
                    # 显示最终伤害
                    st.markdown("---")
                    st.markdown("#### 最终伤害")
                    st.metric("最终伤害值", f"{result['final_damage']:.0f}")
                    
                    # 伤害构成饼图
                    st.markdown("#### 伤害构成分析")
                    damage_components = {
                        "基础攻击力": base_atk * skill_ratio,
                        "额外攻击力": bonus_atk * skill_ratio,
                        "增伤加成": result["damage_with_bonus"] - result["base_damage"],
                        "暴击增益": result["damage_with_crit"] - result["damage_with_bonus"],
                        "反应增伤": result["final_damage"] / result["damage_with_crit"] if result["damage_with_crit"] > 0 else 0,
                        "其他乘区": result["final_damage"] / (result["damage_with_crit"] * calculated_reaction_multiplier) if result["damage_with_crit"] > 0 and calculated_reaction_multiplier > 0 else 0
                    }
                    
                    # 创建饼图数据
                    components_df = pd.DataFrame({
                        "构成": list(damage_components.keys()),
                        "数值": list(damage_components.values())
                    })
                    components_df = components_df[components_df["数值"] > 0]  # 过滤掉0值
                    
                    # 显示饼图
                    if not components_df.empty:
                        st.bar_chart(components_df.set_index("构成"))
                    else:
                        st.info("暂无构成数据")
                        
            except httpx.RequestError as e:
                st.error(f"请求API时出错: {e}")
            except httpx.HTTPStatusError as e:
                st.error(f"API返回错误: {e.response.status_code} - {e.response.text}")
            except Exception as e:
                st.error(f"发生未知错误: {e}")

# 元素反应标签页
with tab3:
    st.markdown("<h2 class='sub-header'>元素反应计算器</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 反应参数设置")
        em = st.number_input("元素精通", value=st.session_state.get('em', 100), min_value=0, max_value=2000, key="em_input", help="角色的元素精通属性")
        base_reaction_multiplier = st.number_input("基础反应倍率", value=st.session_state.get('base_reaction_multiplier', 1.5), min_value=0.0, max_value=10.0, step=0.1, key="base_reaction_multiplier_input", help="基础元素反应倍率（如蒸发1.5、超载2.0等）")
        
        # 更新session_state
        st.session_state.em = em
        st.session_state.base_reaction_multiplier = base_reaction_multiplier
        
        if st.button("🧮 计算反应增伤", type="primary", use_container_width=True):
            with st.spinner("正在计算反应增伤..."):
                # 准备请求数据
                reaction_data = {
                    "em": em,
                    "base_reaction_multiplier": base_reaction_multiplier
                }
                
                try:
                    # 发送请求到后端API
                    with httpx.Client() as client:
                        response = client.post(f"{api_base_url}/calculate_reaction", json=reaction_data)
                        response.raise_for_status()
                        result = response.json()
                    
                    # 显示结果
                    st.markdown("#### 计算结果")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
                        st.metric("反应增伤系数", f"{result['reaction_bonus']*100:.2f}%")
                        st.metric("总反应乘区", f"{result['total_reaction_multiplier']:.2f}")
                        st.markdown("</div>", unsafe_allow_html=True)
                    
                except httpx.RequestError as e:
                    st.error(f"请求API时出错: {e}")
                except httpx.HTTPStatusError as e:
                    st.error(f"API返回错误: {e.response.status_code} - {e.response.text}")
                except Exception as e:
                    st.error(f"发生未知错误: {e}")
        
        # 即使没有点击按钮，也显示元素精通收益图
        st.markdown("#### 元素精通收益")
        # 创建元素精通收益数据
        em_values = np.arange(0, 1500, 50)
        reaction_bonuses = []
        
        for em_val in em_values:
            reaction_req = {"em": em_val, "base_reaction_multiplier": base_reaction_multiplier}
            try:
                with httpx.Client() as client:
                    resp = client.post(f"{api_base_url}/calculate_reaction", json=reaction_req)
                    resp.raise_for_status()
                    reaction_result = resp.json()
                    reaction_bonuses.append(reaction_result["reaction_bonus"])
            except:
                # 如果API调用失败，使用本地计算公式
                reaction_bonus = 2.78 * em_val / (em_val + 1400) if em_val + 1400 != 0 else 0
                reaction_bonuses.append(reaction_bonus)
        
        em_df = pd.DataFrame({
            "元素精通": em_values,
            "反应增伤": reaction_bonuses
        })
        
        st.line_chart(em_df.set_index("元素精通"))
                        
        with col2:
            st.markdown("#### 元素精通收益分析")
            st.info("元素反应伤害加成公式：2.78 × EM ÷ (EM + 1400)")
            st.markdown("""
            **元素精通收益特点**：
            - 收益递减：随着元素精通提升，每点元素精通带来的收益逐渐降低
            - 初期收益高：在较低元素精通时，提升效果明显
            - 后期收益低：在高元素精通时，提升效果不明显
            """)
            
            # 显示当前元素精正的收益
            if em > 0:
                reaction_bonus_current = 2.78 * em / (em + 1400)
                st.markdown(f"**当前元素精通收益**：{reaction_bonus_current*100:.2f}%")
                
                # 显示与常见阈值的对比
                thresholds = [100, 200, 400, 800, 1200]
                st.markdown("**常见元素精通阈值收益对比**：")
                threshold_data = []
                for threshold in thresholds:
                    bonus = 2.78 * threshold / (threshold + 1400)
                    threshold_data.append({"元素精通": threshold, "反应增伤": f"{bonus*100:.2f}%"})
                
                threshold_df = pd.DataFrame(threshold_data)
                st.dataframe(threshold_df, use_container_width=True)


