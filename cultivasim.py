import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="CultivaSim", layout="wide")
st.title("CultivaSim")
st.subheader("배양육 3차원 지지체 구조 최적화")

st.write("기하학적 구조에 따른 공극률과 영양분 확산을 비교합니다.")

n = 25
x, y, z = np.mgrid[-1:1:complex(n), -1:1:complex(n), -1:1:complex(n)]

kind = st.selectbox("지지체 구조", ["평행 섬유형", "정육면체 격자형", "자이로이드형"])
thickness = st.slider("구조 두께", 0.05, 0.30, 0.14)
steps = st.slider("확산 단계", 1, 100, 50)

if kind == "평행 섬유형":
    solid = (np.abs(y) < thickness) | (np.abs(z) < thickness)
elif kind == "정육면체 격자형":
    solid = ((np.abs(x) < thickness) |
             (np.abs(y) < thickness) |
             (np.abs(z) < thickness))
else:
    g = (np.sin(np.pi*x)*np.cos(np.pi*y)
         + np.sin(np.pi*y)*np.cos(np.pi*z)
         + np.sin(np.pi*z)*np.cos(np.pi*x))
    solid = np.abs(g) > thickness*5

pore = ~solid
st.metric("공극률", f"{np.mean(pore)*100:.1f}%")

C = np.zeros((n,n,n))
C[0,:,:] = 1
alpha = 0.12

for _ in range(steps):
    p = np.pad(C, 1, mode="edge")
    lap = (p[2:,1:-1,1:-1] + p[:-2,1:-1,1:-1]
           + p[1:-1,2:,1:-1] + p[1:-1,:-2,1:-1]
           + p[1:-1,1:-1,2:] + p[1:-1,1:-1,:-2]
           - 6*C)
    newC = C + alpha*lap
    C[pore] = np.clip(newC[pore], 0, 1)
    C[solid] = 0
    C[0,:,:] = 1

st.metric("반대편 평균 농도", f"{np.mean(C[-3:,:,:]):.3f}")

fig = go.Figure()
fig.add_trace(go.Scatter3d(
    x=x[pore].flatten(), y=y[pore].flatten(), z=z[pore].flatten(),
    mode="markers",
    marker=dict(size=3, color=C[pore].flatten(),
                colorscale="Viridis", colorbar=dict(title="농도"))
))
fig.update_layout(title="3차원 영양분 확산", height=650)
st.plotly_chart(fig, use_container_width=True)

st.header("구조별 공극률 비교")
for name, mask in [
    ("평행 섬유형", (np.abs(y)<thickness)|(np.abs(z)<thickness)),
    ("정육면체 격자형", (np.abs(x)<thickness)|(np.abs(y)<thickness)|(np.abs(z)<thickness)),
    ("자이로이드형", solid)
]:
    st.write(name, f"{np.mean(~mask)*100:.1f}%")
