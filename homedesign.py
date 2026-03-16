import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from reportlab.pdfgen import canvas
import tempfile
import streamlit.components.v1 as components

st.set_page_config(layout="wide")

st.title("🏠 Advanced House Planner")

# -----------------------------
# PROPERTY SIZE
# -----------------------------

st.sidebar.header("Property Dimension")

plot_width = st.sidebar.number_input("Plot Width (ft)", 10, 300, 60)
plot_height = st.sidebar.number_input("Plot Height (ft)", 10, 300, 80)

# -----------------------------
# HOUSE ORIENTATION
# -----------------------------

st.sidebar.header("House Orientation")

front_side = st.sidebar.selectbox(
    "Front of House Facing",
    ["North","South","East","West"]
)

# -----------------------------
# FLOOR SETTINGS
# -----------------------------

st.sidebar.header("Floor Selection")

floors = ["Ground Floor","First Floor","Second Floor","Third Floor"]

selected_floor = st.sidebar.selectbox("Select Floor", floors)

# floor heights for 3D stacking
floor_height = {
"Ground Floor":0,
"First Floor":12,
"Second Floor":24,
"Third Floor":36
}

# -----------------------------
# ROOM TYPES
# -----------------------------

room_types = [
    "Bedroom","Kitchen","Drawing Room","Bathroom",
    "Dining","Balcony","Garage","Store","Office"
]

# -----------------------------
# SESSION STATE
# -----------------------------

if "rooms" not in st.session_state:
    st.session_state.rooms = []

if "doors" not in st.session_state:
    st.session_state.doors = []

if "windows" not in st.session_state:
    st.session_state.windows = []

if "furniture" not in st.session_state:
    st.session_state.furniture = []

# -----------------------------
# ADD ROOM
# -----------------------------

st.sidebar.header("Add Room")

room_name = st.sidebar.selectbox("Room Type", room_types)

room_w = st.sidebar.number_input("Room Width", 1, 50, 12)
room_h = st.sidebar.number_input("Room Height", 1, 50, 10)

room_x = st.sidebar.number_input("Room Position X", 0, plot_width, 5)
room_y = st.sidebar.number_input("Room Position Y", 0, plot_height, 5)

if st.sidebar.button("Add Room"):

    st.session_state.rooms.append({
        "name": room_name,
        "width": room_w,
        "height": room_h,
        "x": room_x,
        "y": room_y,
        "floor": selected_floor
    })

# -----------------------------
# WALL SETTINGS
# -----------------------------

st.sidebar.header("Wall Settings")

wall_thickness = st.sidebar.slider("Wall Thickness", 2, 20, 8)

# -----------------------------
# ADD DOOR
# -----------------------------

st.sidebar.header("Add Door")

door_x = st.sidebar.number_input("Door X", 0, plot_width, 5)
door_y = st.sidebar.number_input("Door Y", 0, plot_height, 5)

if st.sidebar.button("Add Door"):
    st.session_state.doors.append({"x": door_x, "y": door_y})

# -----------------------------
# ADD WINDOW
# -----------------------------

st.sidebar.header("Add Window")

win_x = st.sidebar.number_input("Window X", 0, plot_width, 10)
win_y = st.sidebar.number_input("Window Y", 0, plot_height, 10)

if st.sidebar.button("Add Window"):
    st.session_state.windows.append({"x": win_x, "y": win_y})

# -----------------------------
# ADD FURNITURE
# -----------------------------

st.sidebar.header("Furniture")

furniture_type = st.sidebar.selectbox(
    "Furniture Type",
    ["Bed","Sofa","Table","Chair","TV","Dining Table"]
)

fx = st.sidebar.number_input("Furniture X", 0, plot_width, 20)
fy = st.sidebar.number_input("Furniture Y", 0, plot_height, 20)

if st.sidebar.button("Add Furniture"):

    st.session_state.furniture.append({
        "name": furniture_type,
        "x": fx,
        "y": fy
    })

# -----------------------------
# EDIT DELETE ROOM
# -----------------------------

st.sidebar.header("Edit / Delete Room")

if len(st.session_state.rooms) > 0:

    idx = st.sidebar.selectbox(
        "Select Room",
        range(len(st.session_state.rooms)),
        format_func=lambda i: st.session_state.rooms[i]["name"]
    )

    r = st.session_state.rooms[idx]

    new_w = st.sidebar.number_input("Edit Width", 1, 50, r["width"])
    new_h = st.sidebar.number_input("Edit Height", 1, 50, r["height"])
    new_x = st.sidebar.number_input("Edit X", 0, plot_width, r["x"])
    new_y = st.sidebar.number_input("Edit Y", 0, plot_height, r["y"])

    if st.sidebar.button("Update Room"):

        st.session_state.rooms[idx]["width"] = new_w
        st.session_state.rooms[idx]["height"] = new_h
        st.session_state.rooms[idx]["x"] = new_x
        st.session_state.rooms[idx]["y"] = new_y

    if st.sidebar.button("Delete Room"):
        st.session_state.rooms.pop(idx)

# -----------------------------
# 2D FLOOR PLAN
# -----------------------------

st.subheader("2D Floor Plan")

fig = go.Figure()

fig.add_shape(
    type="rect",
    x0=0,
    y0=0,
    x1=plot_width,
    y1=plot_height,
    line=dict(width=4)
)

# FRONT SIDE INDICATOR

fig.add_annotation(
    x=plot_width/2,
    y=plot_height+3,
    text=f"FRONT ({front_side})",
    showarrow=True,
    arrowhead=3
)

# ROOMS

for room in st.session_state.rooms:

    x0=room["x"]
    y0=room["y"]
    x1=x0+room["width"]
    y1=y0+room["height"]

    fig.add_shape(
        type="rect",
        x0=x0,
        y0=y0,
        x1=x1,
        y1=y1,
        line=dict(width=wall_thickness)
    )

    fig.add_annotation(
        x=(x0+x1)/2,
        y=(y0+y1)/2,
        text=f"{room['name']}<br>{room['width']}x{room['height']} ft<br>{room['floor']}",
        showarrow=False
    )

# DOORS

for d in st.session_state.doors:

    fig.add_trace(go.Scatter(
        x=[d["x"]],
        y=[d["y"]],
        mode="markers+text",
        text=["Door"],
        marker=dict(size=12,color="green")
    ))

# WINDOWS

for w in st.session_state.windows:

    fig.add_trace(go.Scatter(
        x=[w["x"]],
        y=[w["y"]],
        mode="markers+text",
        text=["Window"],
        marker=dict(size=12,color="blue")
    ))

# FURNITURE

for f in st.session_state.furniture:

    fig.add_trace(go.Scatter(
        x=[f["x"]],
        y=[f["y"]],
        mode="markers+text",
        text=[f["name"]],
        marker=dict(size=10,color="orange")
    ))

fig.update_layout(
    height=650,
    xaxis=dict(range=[0,plot_width]),
    yaxis=dict(range=[0,plot_height])
)

st.plotly_chart(fig,use_container_width=True)

# -----------------------------
# ROOM TABLE
# -----------------------------

st.subheader("Room Details")

if len(st.session_state.rooms)>0:
    df=pd.DataFrame(st.session_state.rooms)
    st.dataframe(df)

# -----------------------------
# 3D HOUSE VIEW
# -----------------------------

st.subheader("3D House View")

fig3d=go.Figure()

wall_height=10

for room in st.session_state.rooms:

    x=room["x"]
    y=room["y"]
    w=room["width"]
    h=room["height"]

    z_base=floor_height[room["floor"]]

    # FLOOR

    fig3d.add_trace(go.Mesh3d(
        x=[x,x+w,x+w,x],
        y=[y,y,y+h,y+h],
        z=[z_base,z_base,z_base,z_base],
        i=[0,0],
        j=[1,2],
        k=[2,3],
        color="lightgrey",
        opacity=1
    ))

    # WALLS

    fig3d.add_trace(go.Mesh3d(
        x=[x,x+w,x+w,x],
        y=[y,y,y,y],
        z=[z_base,z_base,z_base+wall_height,z_base+wall_height],
        color="white"
    ))

    fig3d.add_trace(go.Mesh3d(
        x=[x+w,x+w,x+w,x+w],
        y=[y,y+h,y+h,y],
        z=[z_base,z_base,z_base+wall_height,z_base+wall_height],
        color="white"
    ))

    fig3d.add_trace(go.Mesh3d(
        x=[x,x+w,x+w,x],
        y=[y+h,y+h,y+h,y+h],
        z=[z_base,z_base,z_base+wall_height,z_base+wall_height],
        color="white"
    ))

    fig3d.add_trace(go.Mesh3d(
        x=[x,x,x,x],
        y=[y,y+h,y+h,y],
        z=[z_base,z_base,z_base+wall_height,z_base+wall_height],
        color="white"
    ))

    # ROOM LABEL IN 3D

    fig3d.add_trace(go.Scatter3d(
        x=[x+w/2],
        y=[y+h/2],
        z=[z_base+wall_height+1],
        mode="text",
        text=[f"{room['name']} {w}x{h} ft"],
        textposition="top center"
    ))

fig3d.update_layout(
    height=650,
    scene=dict(
        xaxis_title="Width",
        yaxis_title="Length",
        zaxis_title="Height"
    )
)

st.plotly_chart(fig3d,use_container_width=True)

# -----------------------------
# EXPORT PDF
# -----------------------------

st.subheader("Export Plan")

if st.button("Export PDF"):

    tmp=tempfile.NamedTemporaryFile(delete=False)

    c=canvas.Canvas(tmp.name)

    c.drawString(100,800,"House Floor Plan")

    y=780

    for room in st.session_state.rooms:

        c.drawString(
            100,
            y,
            f"{room['name']} {room['width']} x {room['height']} ft {room['floor']}"
        )

        y-=20

    c.save()

    with open(tmp.name,"rb") as f:

        st.download_button(
            "Download Floor Plan PDF",
            f,
            file_name="house_plan.pdf"
        )

# -----------------------------
# 3D WALKTHROUGH
# -----------------------------

st.subheader("🏠 Real 3D Walkthrough")

threejs_code="""
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>

<script>

var scene=new THREE.Scene();

var camera=new THREE.PerspectiveCamera(75,window.innerWidth/500,0.1,1000);

var renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setSize(window.innerWidth,500);
document.body.appendChild(renderer.domElement);

var floor=new THREE.Mesh(
new THREE.PlaneGeometry(100,100),
new THREE.MeshBasicMaterial({color:0xcccccc})
);

floor.rotation.x=-Math.PI/2;
scene.add(floor);

var person=new THREE.Mesh(
new THREE.SphereGeometry(1),
new THREE.MeshBasicMaterial({color:0x0000ff})
);

person.position.set(-10,1,0);
scene.add(person);

camera.position.set(0,10,30);

function animate(){

requestAnimationFrame(animate);

person.position.x+=0.05;

if(person.position.x>10){
person.position.x=-10;
}

renderer.render(scene,camera);

}

animate();

</script>
"""

components.html(threejs_code,height=520)