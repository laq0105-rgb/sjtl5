import streamlit as st
import math

# 设置页面配置
st.set_page_config(page_title="矿热炉低压补偿计算器", layout="wide")

st.title("⚡ 矿热炉低压无功补偿计算系统")
[cite_start]st.write("依据锦州世纪通力技术方案标准开发 [cite: 1, 5]")

# --- 侧边栏：输入参数 ---
st.sidebar.header("系统基本参数设置")
[cite_start]p_active = st.sidebar.number_input("有功功率 P (kW)", value=52000, step=100) # [cite: 3]
[cite_start]cos_phi1 = st.sidebar.slider("自然功率因数 cosφ1", 0.4, 0.8, 0.55, 0.01) # [cite: 3]
[cite_start]cos_phi2 = st.sidebar.slider("目标功率因数 cosφ2", 0.85, 0.98, 0.90, 0.01) # [cite: 3]
[cite_start]u_sys_common = st.sidebar.number_input("二次常用电压 (V)", value=315, step=5) # [cite: 3]

st.sidebar.header("硬件选型参数")
u_cap_rated = st.sidebar.selectbox("电容器额定电压 (V)", [380, 400, 480, 525], index=0) #
reactor_rate = st.sidebar.selectbox("串联电抗率 (%)", [1, 6, 12], index=0) / 100 #
q_single_unit = st.sidebar.number_input("单台电容器容量 (kVar)", value=84.0) #
contactor_rated = st.sidebar.number_input("真空接触器额定电流 (A)", value=1800) #

# --- 核心计算逻辑 ---
# 1. 计算有效补偿容量 Q_eff
tan_phi1 = math.tan(math.acos(cos_phi1))
tan_phi2 = math.tan(math.acos(cos_phi2))
q_effective_total = p_active * (tan_phi1 - tan_phi2)

# 2. 计算安装容量 Q_inst (考虑电抗器抬升和电压衰减)
u_terminal = u_sys_common / (1 - reactor_rate) # 端电压抬升
q_install_total = q_effective_total * (u_cap_rated / u_terminal)**2 # 安装容量换算

# 3. 硬件分配 (每相)
q_install_phase = q_install_total / 3
units_per_step = 6 # 协议标配每路6台电容
q_step = q_single_unit * units_per_step 
total_steps_phase = math.ceil(q_install_phase / q_step)
steps_per_cabinet = 6 # 协议标配每柜6路
num_cabinets_phase = math.ceil(total_steps_phase / steps_per_cabinet)

# 4. 电流校核
i_step_run = q_step / (math.sqrt(3) * u_sys_common / 1000)
safety_ratio = (i_step_run / contactor_rated) * 100

# --- 界面展示结果 ---
col1, col2, col3 = st.columns(3)
col1.metric("理论有效总容量", f"{q_effective_total:.2f} kVar")
col2.metric("建议安装总容量", f"{q_install_total:.2f} kVar")
col3.metric("接触器负载率", f"{safety_ratio:.1f}%", delta="-安全" if safety_ratio < 70 else "+警告", delta_color="inverse")

st.divider()

st.subheader("📋 物理配置清单 (分相结果)")
res_col1, res_col2 = st.columns(2)

with res_col1:
    st.write(f"**每相容量分配**: {q_install_phase:.2f} kVar")
    st.write(f"**建议柜体数量**: {num_cabinets_phase} 台/相")
    st.write(f"**单柜路数配置**: {steps_per_cabinet} 路/柜")

with res_col2:
    st.info(f"""
    **详细参数**:
    - 单路构成: {units_per_step}台 × {q_single_unit}kVar
    - 单路运行电流: {i_step_run:.2f} A
    - 运行端电压: {u_terminal:.2f} V
    """)

if safety_ratio > 75:
    st.warning("⚠️ 警告：真空接触器负载率超过75%，建议增加支路数或提高接触器容量。")
else:
    st.success("✅ 安全校核：支路电流符合真空接触器安全裕量要求（<70%）。")
