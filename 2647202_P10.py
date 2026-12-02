import streamlit as st
import pandas as pd
import db_operations as db

st.set_page_config(page_title="FIA WEC Telemetry DBMS", layout="wide")

COLUMNS = [
    "Car Number", "Team Name", "Driver Name", "Manufacturer",
    "Vehicle Class", "Top Speed (km/h)", "Avg Speed (KPH)", "Laps Completed"
]
VEHICLE_CLASSES = ["HYPERCAR", "LMP2", "LMGT3"]

# Header
st.title("FIA WEC Telemetry Management System")

# ==========================================
# DATABASE SELECTION (IN-DASHBOARD)
# ==========================================
with st.container(border=True):
    top_left, top_right = st.columns([4, 1])
    top_left.subheader("Database Selection")

    c_db, c_ops = st.columns(2)
    with c_db:
        db_type = st.selectbox("Database", ["SQLite", "MySQL"])
    with c_ops:
        st.text_input("Operations", value="CRUD", disabled=True)

    if db_type == "SQLite":
        connected, status_msg = db.sqlite_init()
    else:
        connected, status_msg = db.mysql_init()

    with top_right:
        if connected:
            st.success("Connected")
        else:
            st.error("Disconnected")

if not connected:
    st.error(status_msg)
    st.stop()

# Fetch current records for dashboard KPIs & Graphs
all_rows = db.sqlite_read_all() if db_type == "SQLite" else db.mysql_read_all()
df_all = pd.DataFrame(all_rows, columns=COLUMNS) if all_rows else pd.DataFrame(columns=COLUMNS)

# ==========================================
# NAVIGATION & CRUD OPERATIONS
# ==========================================
st.subheader("Navigation")
choice = st.radio("Navigation", ["Create", "Read", "Update", "Delete"], horizontal=True, label_visibility="collapsed")

# 1. CREATE
if choice == "Create":
    st.markdown(f"### Add New Record ({db_type})")
    with st.form("create_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            car_number = st.number_input("Car Number", min_value=1, max_value=999, step=1)
            team_name = st.text_input("Team Name", placeholder="e.g., Ferrari AF Corse")
            driver_name = st.text_input("Driver Name", placeholder="e.g., Nicklas Nielsen")
            manufacturer = st.text_input("Manufacturer", placeholder="e.g., Ferrari")
        with c2:
            vehicle_class = st.selectbox("Vehicle Class", VEHICLE_CLASSES)
            top_speed = st.number_input("Top Speed (km/h)", min_value=100.0, max_value=400.0, value=330.0)
            avg_kph = st.number_input("Avg Speed (KPH)", min_value=50.0, max_value=300.0, value=215.0)
            laps = st.number_input("Laps Completed", min_value=0, max_value=500, value=300, step=1)

        if st.form_submit_button("Insert Record", type="primary"):
            if not team_name.strip() or not driver_name.strip() or not manufacturer.strip():
                st.error("Team Name, Driver Name, and Manufacturer are required.")
            elif avg_kph > top_speed:
                st.error("Average speed cannot be greater than top speed.")
            else:
                if db_type == "SQLite":
                    ok, msg = db.sqlite_insert_car(car_number, team_name.strip(), driver_name.strip(), manufacturer.strip(), vehicle_class, top_speed, avg_kph, laps)
                else:
                    ok, msg = db.mysql_insert_car(car_number, team_name.strip(), driver_name.strip(), manufacturer.strip(), vehicle_class, top_speed, avg_kph, laps)

                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

# 2. READ
elif choice == "Read":
    st.markdown(f"### View & Search Records ({db_type})")
    f1, f2, f3 = st.columns([2, 2, 3])
    selected_class = f1.selectbox("Filter by Class", ["All"] + VEHICLE_CLASSES)
    min_speed = f2.slider("Minimum Top Speed (km/h)", 0.0, 360.0, 0.0, step=5.0)
    search_text = f3.text_input("Search (Car #, Team, or Driver)", placeholder="Type to search...")

    if db_type == "SQLite":
        rows = db.sqlite_read_filtered(selected_class, min_speed, search_text)
    else:
        rows = db.mysql_read_filtered(selected_class, min_speed, search_text)

    if rows:
        st.dataframe(pd.DataFrame(rows, columns=COLUMNS), use_container_width=True, hide_index=True)
    else:
        st.warning("No matching records found.")

# 3. UPDATE
elif choice == "Update":
    st.markdown(f"### Update Existing Record ({db_type})")
    if not all_rows:
        st.info("No records available to update.")
    else:
        car_ids = [r[0] for r in all_rows]
        selected_id = st.selectbox("Select Car Number", car_ids)
        car = db.sqlite_get_car(selected_id) if db_type == "SQLite" else db.mysql_get_car(selected_id)

        if car:
            with st.form("update_form"):
                c1, c2 = st.columns(2)
                with c1:
                    st.text_input("Car Number", value=str(car[0]), disabled=True)
                    team_name = st.text_input("Team Name", value=car[1])
                    driver_name = st.text_input("Driver Name", value=car[2])
                    manufacturer = st.text_input("Manufacturer", value=car[3])
                with c2:
                    idx = VEHICLE_CLASSES.index(car[4]) if car[4] in VEHICLE_CLASSES else 0
                    vehicle_class = st.selectbox("Vehicle Class", VEHICLE_CLASSES, index=idx)
                    top_speed = st.number_input("Top Speed (km/h)", min_value=100.0, max_value=400.0, value=float(car[5]))
                    avg_kph = st.number_input("Avg Speed (KPH)", min_value=50.0, max_value=300.0, value=float(car[6]))
                    laps = st.number_input("Laps Completed", min_value=0, max_value=500, value=int(car[7]), step=1)

                if st.form_submit_button("Update Record", type="primary"):
                    if not team_name.strip() or not driver_name.strip() or not manufacturer.strip():
                        st.error("Text fields cannot be empty.")
                    else:
                        if db_type == "SQLite":
                            ok, msg = db.sqlite_update_car(selected_id, team_name.strip(), driver_name.strip(), manufacturer.strip(), vehicle_class, top_speed, avg_kph, laps)
                        else:
                            ok, msg = db.mysql_update_car(selected_id, team_name.strip(), driver_name.strip(), manufacturer.strip(), vehicle_class, top_speed, avg_kph, laps)

                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

# 4. DELETE
elif choice == "Delete":
    st.markdown(f"### Delete Record ({db_type})")
    if not all_rows:
        st.info("No records available to delete.")
    else:
        car_ids = [r[0] for r in all_rows]
        selected_id = st.selectbox("Select Car Number to Delete", car_ids)
        car = db.sqlite_get_car(selected_id) if db_type == "SQLite" else db.mysql_get_car(selected_id)

        if car:
            st.dataframe(pd.DataFrame([car], columns=COLUMNS), use_container_width=True, hide_index=True)
            confirm = st.checkbox(f"Confirm permanent deletion of Car #{selected_id}")
            if st.button("Delete Record", type="primary", disabled=not confirm):
                if db_type == "SQLite":
                    ok, msg = db.sqlite_delete_car(selected_id)
                else:
                    ok, msg = db.mysql_delete_car(selected_id)

                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

# ==========================================
# LIVE TELEMETRY DASHBOARD & GRAPHS
# ==========================================
st.divider()
st.subheader(f"Live Telemetry Overview ({db_type})")

if df_all.empty:
    st.info("Insert records to view telemetry charts and metrics.")
else:
    # KPI Metrics
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Cars", len(df_all))
    k2.metric("Highest Top Speed", f"{df_all['Top Speed (km/h)'].max():.1f} km/h")
    k3.metric("Fleet Avg Speed", f"{df_all['Avg Speed (KPH)'].mean():.1f} KPH")
    k4.metric("Total Laps Logged", int(df_all["Laps Completed"].sum()))

    # Graphs
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Top Speed vs. Avg Speed by Car**")
        chart_df = df_all.copy()
        chart_df["Car"] = "#" + chart_df["Car Number"].astype(str) + " " + chart_df["Manufacturer"]
        st.bar_chart(chart_df.set_index("Car")[["Top Speed (km/h)", "Avg Speed (KPH)"]])

    with g2:
        st.markdown("**Laps Completed by Vehicle Class**")
        class_laps = df_all.groupby("Vehicle Class")["Laps Completed"].sum()
        st.bar_chart(class_laps)