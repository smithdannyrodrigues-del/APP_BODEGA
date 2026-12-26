import streamlit as st
if "acceso" not in st.session_state:
    st.session_state.acceso = False

if not st.session_state.acceso:
    st.title("🔒 Acceso Privado")
    pin = st.text_input("Ingresa el PIN:", type="password")
    if st.button("Entrar"):
        if pin == st.secrets["APP_PIN"]:
            st.session_state.acceso = True
            st.rerun()
        else:
            st.error("❌ PIN incorrecto")
    st.stop()
import pandas as pd
import json
from PIL import Image
from google import genai
from supabase import create_client
SUPABASE_URL = "https://auusvdssmufwegkvxbzy.supabase.co"
SUPABASE_KEY = "sb_publishable_czddpYhZYG9gqBK4ho4NHw_Y9AJG91G"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
if "pagina" not in st.session_state:
    st.session_state.pagina = "inicio"

def ir_a(destino):
    st.session_state.pagina = destino

st.markdown("""
<style>
/* 1. Botones grandes del menú 2x3 */
div[class*="st-key-btn_"] button {
    min-height: 110px;
    border-radius: 16px;
    border: none;
    box-shadow: 0 4px 10px rgba(0,0,0,0.08);
}
div[class*="st-key-btn_"] button p {
    font-size: 22px !important;
    font-weight: 700 !important;
    color: #FFFFFF !important;
}
.st-key-btn_vender button { background-color: #52B788 !important; }
.st-key-btn_fiados button { background-color: #E09F3E !important; }
.st-key-btn_inv button { background-color: #5B8FB9 !important; }
.st-key-btn_otros button { background-color: #E07A5F !important; }
.st-key-btn_cuentas button { background-color: #8367C7 !important; }
.st-key-btn_ia button { background-color: #334155 !important; }

/* 2. Botón Volver al inicio (texto oscuro que sí se lee) */
div.st-key-btn_volver button {
    min-height: 60px !important;
    border-radius: 12px !important;
    background-color: #CBD5E1 !important;
    border: 2px solid #94A3B8 !important;
}
div.st-key-btn_volver button p {
    font-size: 20px !important;
    font-weight: 800 !important;
    color: #0F172A !important;
}

/* 3. Formularios grandes para vista cansada (Vender, Fiados, Pérdidas) */
label p {
    font-size: 20px !important;
    font-weight: 700 !important;
    color: #0F172A !important;
}
input, div[data-baseweb="select"] > div {
    font-size: 20px !important;
    min-height: 52px !important;
}
div[data-testid="stFormSubmitButton"] button {
    min-height: 62px !important;
    width: 100% !important;
    border-radius: 12px !important;
    background-color: #52B788 !important;
    border: none !important;
}
div[data-testid="stFormSubmitButton"] button p {
    font-size: 22px !important;
    font-weight: 700 !important;
    color: #FFFFFF !important;
}
</style>
""", unsafe_allow_html=True)




if st.session_state.pagina == "cuentas":

    v_res = supabase.table("ventas").select("tipo_venta, total").execute().data
    a_res = supabase.table("abonos").select("monto").execute().data

    contado = sum(v["total"] for v in v_res if v["tipo_venta"] == "Contado")
    fiado = sum(v["total"] for v in v_res if v["tipo_venta"] == "Fiado")
    abonado = sum(a["monto"] for a in a_res)

    c1, c2, c3 = st.columns(3)
    c1.metric("💵 Plata que entró", f"S/ {contado + abonado:.2f}")
    c2.metric("📒 Fiados en la calle", f"S/ {max(0, fiado - abonado):.2f}")
    c3.metric("📈 Total vendido", f"S/ {contado + fiado:.2f}")
    st.divider()
    st.subheader("🧾 Últimos ingresos (Contado)")
    ing_res = supabase.table("ventas").select("fecha, total, metodo_pago, clientes(alias)").eq("tipo_venta", "Contado").order("fecha", desc=True).limit(30).execute().data
    if ing_res:
        df_ing = pd.DataFrame([{
            "Fecha": x["fecha"][:10],
            "Quién pagó": x["clientes"]["alias"] if x.get("clientes") else "Cliente de paso",
            "Método": x["metodo_pago"],
            "Monto": f"S/ {x['total']:.2f}"
        } for x in ing_res])
        st.dataframe(df_ing, use_container_width=True, hide_index=True)
    else:
        st.info("Aún no hay ingresos al contado registrados.")
try:
    cfg_res = supabase.table("configuracion").select("valor").eq("clave", "nombre_bodega").execute().data
    NOMBRE_BODEGA = cfg_res[0]["valor"] if cfg_res else st.secrets.get("NOMBRE_BODEGA", "Bodega Marda")
except Exception as e:
    st.warning(f"No se pudo leer configuración: {e}")
    NOMBRE_BODEGA = st.secrets.get("NOMBRE_BODEGA", "Bodega Marda")

if st.session_state.pagina == "inicio":
    col_tit, col_cfg = st.columns([5, 1])
    with col_tit:
        st.title(f"🛒 {NOMBRE_BODEGA}")
    with col_cfg:
        with st.popover("⚙️"):
            nuevo_nom = st.text_input("Nombre de la tienda:", value=NOMBRE_BODEGA)
            if st.button("Guardar nombre", use_container_width=True):
                if nuevo_nom.strip():
                    try:
                        res = supabase.table("configuracion").update({"valor": nuevo_nom.strip()}).eq("clave", "nombre_bodega").execute()
                        if not res.data:
                            supabase.table("configuracion").insert({"clave": "nombre_bodega", "valor": nuevo_nom.strip()}).execute()
                        st.rerun()
                    except Exception as e:
                        st.session_state["err_cfg"] = str(e)
    if "err_cfg" in st.session_state:
        st.error(f"Error al guardar: {st.session_state.pop('err_cfg')}")
    st.write("Toca una opción para empezar:")

    c1, c2 = st.columns(2)
    with c1:
        st.button("🛒 Vender", key="btn_vender", use_container_width=True, on_click=ir_a, args=("vender",))
        st.button("📦 Inventario", key="btn_inv", use_container_width=True, on_click=ir_a, args=("inv",))
        st.button("📊 Ver mis cuentas", key="btn_cuentas", use_container_width=True, on_click=ir_a, args=("cuentas",))
    with c2:
        st.button("📒 Fiados", key="btn_fiados", use_container_width=True, on_click=ir_a, args=("fiados",))
        st.button("🏠 Retiros y Pérdidas", key="btn_otros", use_container_width=True, on_click=ir_a, args=("otros",))
        st.button("🤖 IA", key="btn_ia", use_container_width=True, on_click=ir_a, args=("ia",))
else:
    st.button("⬅️ Volver al inicio", key="btn_volver", use_container_width=True, on_click=ir_a, args=("inicio",))
    st.divider()
    



respuesta = supabase.table("productos").select("*").execute()
df_productos = pd.DataFrame(respuesta.data)
opciones_productos = {f"{p['nombre']} (S/ {p['precio_venta']})": p for p in respuesta.data}
if st.session_state.pagina == "inv":
    st.subheader("Lista de Productos")
    st.dataframe(df_productos)
    col_stock = "stock_actual" if "stock_actual" in df_productos.columns else "stock"

    tipo_stock_nuevo: str = st.radio("¿Cómo se cuenta este producto?", ["📦 Unidades (1, 2, 3...)", "⚖️ Kilos / A granel (kg)"], horizontal=True, key="rad_nuevo")
    with st.form("form_nuevo_prod", clear_on_submit=True):
        nuevo_nombre = st.text_input("Nombre del producto (ej. Arroz 1kg):")
        nuevo_precio = st.number_input("Precio de venta (S/):", min_value=0.10, value=1.00, step=0.10)
        if "Unidades" in tipo_stock_nuevo:
            nuevo_stock = st.number_input("Stock inicial (unidades):", min_value=0, value=10, step=1)
        else:
            nuevo_stock = st.number_input("Stock inicial (kilos):", min_value=0.0, value=10.0, step=0.5)
        btn_crear = st.form_submit_button("Guardar Producto")
    if btn_crear:
        if nuevo_nombre.strip():
            supabase.table("productos").insert({
                "nombre": nuevo_nombre.strip(),
                "precio_venta": nuevo_precio,
                col_stock: nuevo_stock
            }).execute()
            st.success(f"✅ '{nuevo_nombre.strip()}' agregado.")
            st.rerun()
        else:
            st.warning("⚠️ Escribe el nombre del producto.")

    with st.expander("✏️ Editar Precio o Stock"):
        prod_edit = st.selectbox("Elige el producto a editar:", list(opciones_productos.keys()), key="sel_edit")
        p_actual = opciones_productos[prod_edit]
        tipo_stock_edit = st.radio("¿Cómo se cuenta?", ["📦 Unidades", "⚖️ Kilos / A granel"], horizontal=True, key="rad_edit")
        with st.form("form_edit_prod"):
            edit_precio = st.number_input("Nuevo precio (S/):", min_value=0.10, value=float(p_actual["precio_venta"]), step=0.10)
            stock_val = float(p_actual.get(col_stock, 0))
            if "Unidades" in tipo_stock_edit:
                edit_stock = st.number_input("Nuevo stock (unidades):", min_value=0, value=int(round(stock_val)), step=1)
            else:
                edit_stock = st.number_input("Nuevo stock (kilos):", min_value=0.0, value=stock_val, step=0.5)
            btn_edit = st.form_submit_button("Actualizar Producto")
        if btn_edit:
            supabase.table("productos").update({
                "precio_venta": edit_precio,
                col_stock: edit_stock
            }).eq("id", p_actual["id"]).execute()
            st.success("✅ Producto actualizado.")
            st.rerun()

    with st.expander("🗑️ Quitar Producto"):
        prod_del = st.selectbox("Elige el producto a quitar:", list(opciones_productos.keys()), key="sel_del")
        if st.button("Eliminar definitivamente", type="primary"):
            try:
                supabase.table("productos").delete().eq("id", opciones_productos[prod_del]["id"]).execute()
                st.success("🗑️ Producto eliminado.")
                st.rerun()
            except Exception:
                st.error("⚠️ No se puede borrar porque este producto ya tiene ventas registradas en el historial.")
st.divider()
if st.session_state.pagina == "vender":
    st.subheader("➕ Registrar Venta por Producto")

    res_clientes = supabase.table("clientes").select("id, alias").execute()
    opciones_clientes = {"Ninguno (Contado)": None}
    for c in res_clientes.data:
        opciones_clientes[c["alias"]] = c["id"]

    opciones_productos = {}
    for p in respuesta.data:
        etiqueta = f"{p['nombre']} (S/ {p['precio_venta']})"
        opciones_productos[etiqueta] = p
    modo_venta = st.radio("¿Cómo va a cobrar?", ["📦 Por unidad (1, 2, 3...)", "💵 Por plata / Al peso (S/)"], horizontal=True)
    tipo_venta = st.radio("Tipo de venta:", ["Contado", "Fiado"], horizontal=True)

    with st.form("form_venta"):
        producto_elegido = st.selectbox("Producto", list(opciones_productos.keys()))
        if "Por unidad" in modo_venta:
            cantidad = st.number_input("¿Cuántas unidades lleva? (ej. 1 detergente):", min_value=1, value=1, step=1)
            monto_directo = 0.0
        else:
            cantidad = 0.0
            monto_directo = st.number_input("¿Cuánto va a cobrar en S/? (ej. 0.20, 0.50, 6.00):", min_value=0.10, value=0.50, step=0.10)

        etiqueta_cliente = "Cliente (obligatorio):" if tipo_venta == "Fiado" else "Cliente (opcional):"
        cliente_elegido = st.selectbox(etiqueta_cliente, list(opciones_clientes.keys()))

        if tipo_venta == "Fiado":
            metodo_pago = "Pendiente"
        else:
            metodo_pago = st.selectbox("Método de pago:", ["Efectivo", "Yape", "Plin"])

        boton_guardar = st.form_submit_button("Guardar Venta")

    if boton_guardar:
        cliente_id = opciones_clientes[cliente_elegido]
        if tipo_venta == "Fiado" and cliente_id is None:
            st.warning("⚠️ Para una venta Fiado debes elegir un cliente.")
            st.stop()
        prod = opciones_productos[producto_elegido]
        precio_unitario = float(prod["precio_venta"])

        if monto_directo > 0:
            total = monto_directo
            cantidad_final = round(monto_directo / precio_unitario, 3)
        else:
            total = precio_unitario * cantidad
            cantidad_final = cantidad

        pagado = True if tipo_venta == "Contado" else False

        res_venta = supabase.table("ventas").insert({
            "cliente_id": cliente_id,
            "tipo_venta": tipo_venta,
            "metodo_pago": metodo_pago,
            "pagado": pagado,
            "total": total
        }).execute()

        venta_id = res_venta.data[0]["id"]

        supabase.table("detalle_ventas").insert({
            "venta_id": venta_id,
            "producto_id": prod["id"],
            "cantidad": cantidad_final,
            "precio_unitario": precio_unitario,
            "subtotal": total
        }).execute()

        st.success(f"¡Venta #{venta_id} guardada! Cantidad: {cantidad_final} | Total: S/ {total:.2f}")
        st.divider()
elif st.session_state.pagina == "fiados":
    st.subheader("📋 Deudores (Fiados Pendientes)")
    with st.expander("➕ Agregar Cliente Nuevo"):
        with st.form("form_nuevo_cliente", clear_on_submit=True):
            nuevo_alias = st.text_input("Nombre o apodo del cliente:")
            btn_cliente = st.form_submit_button("Guardar Cliente")
        if btn_cliente:
            if nuevo_alias.strip():
                supabase.table("clientes").insert({"alias": nuevo_alias.strip()}).execute()
                st.success(f"✅ Cliente '{nuevo_alias.strip()}' guardado.")
                st.rerun()
            else:
                st.warning("⚠️ Escribe un nombre antes de guardar.") 
    fiados_res = supabase.table("ventas").select("cliente_id, total, clientes(alias)").eq("tipo_venta", "Fiado").execute()
    abonos_res = supabase.table("abonos").select("cliente_id, monto").execute()

    df_fiados = pd.DataFrame([{"cliente_id": f["cliente_id"], "Cliente": f["clientes"]["alias"], "Fiado": f["total"]} for f in fiados_res.data])

    if not df_fiados.empty:
        deudas = df_fiados.groupby(["cliente_id", "Cliente"], as_index=False)["Fiado"].sum()
        df_abonos = pd.DataFrame(abonos_res.data)
        
        if not df_abonos.empty:
            pagos = df_abonos.groupby("cliente_id", as_index=False)["monto"].sum()
            deudas = deudas.merge(pagos, on="cliente_id", how="left").fillna(0)
            deudas["Deuda (S/)"] = deudas["Fiado"] - deudas["monto"]
        else:
            deudas["Deuda (S/)"] = deudas["Fiado"]
            
        deudas_activas = deudas[deudas["Deuda (S/)"] > 0][["Cliente", "Deuda (S/)"]]
        st.dataframe(deudas_activas, use_container_width=True, hide_index=True)
    else:
        st.info("🎉 No hay deudas pendientes.")

        st.subheader("💵 Registrar Abono (Pago de Fiado)")

    clientes_res = supabase.table("clientes").select("id, alias").execute()
    mapa_clientes = {c["alias"]: c["id"] for c in clientes_res.data}

    with st.form("form_cobrar"):
        cliente_pagar = st.selectbox("¿Quién viene a pagar?", list(mapa_clientes.keys()))
        monto_abono = st.number_input("¿Cuánto deja a cuenta? (S/)", min_value=0.10, step=0.50, format="%.2f")
        metodo_cobro = st.selectbox("¿Cómo paga?", ["Efectivo", "Yape", "Plin"])
        btn_cobrar = st.form_submit_button("Registrar Abono")

    if btn_cobrar:
        supabase.table("abonos").insert({
            "cliente_id": mapa_clientes[cliente_pagar],
            "monto": monto_abono,
            "metodo_pago": metodo_cobro
        }).execute()
        st.success(f"✅ Abono de S/ {monto_abono:.2f} registrado para {cliente_pagar}")
        st.rerun()

    with st.expander("📜 Ver Estado de Cuenta (Historial)"):
        cliente_ver = st.selectbox("Elegir cliente:", list(mapa_clientes.keys()), key="ver_historial")
        id_ver = mapa_clientes[cliente_ver]

        # 1. Qué llevó fiado
        res_f = supabase.table("ventas").select("fecha, detalle_ventas(cantidad, subtotal, productos(nombre))").eq("cliente_id", id_ver).eq("tipo_venta", "Fiado").order("fecha", desc=True).execute()
        filas_f = [
            {"Fecha": v["fecha"][:10], "Producto": d["productos"]["nombre"], "Cant.": d["cantidad"], "S/": d["subtotal"]}
            for v in res_f.data for d in v["detalle_ventas"]
        ]
        st.write("**🛒 Qué llevó (Fiados):**")
        if filas_f:
            st.dataframe(pd.DataFrame(filas_f), use_container_width=True, hide_index=True)
        else:
            st.info("Sin fiados.")

        # 2. Qué pagó
        res_a = supabase.table("abonos").select("fecha, monto, metodo_pago").eq("cliente_id", id_ver).order("fecha", desc=True).execute()
        filas_a = [{"Fecha": a["fecha"][:10], "Abonó (S/)": a["monto"], "Método": a["metodo_pago"]} for a in res_a.data]
        st.write("**💵 Qué pagó (Abonos):**")
        if filas_a:
            st.dataframe(pd.DataFrame(filas_a), use_container_width=True, hide_index=True)
        else:
            st.info("Sin abonos.")
    st.divider()
elif st.session_state.pagina == "otros":
    st.subheader("⚠️ Registro de Pérdidas")

    with st.form("form_perdida"):
        prod_perdida = st.selectbox("Producto perdido:", list(opciones_productos.keys()))
        cant_perdida = st.number_input("Cantidad perdida:", min_value=0.1, value=1.0, step=0.5)
        causa_perdida = st.selectbox("Causa:", ["Roedor", "Rotura", "Vencimiento", "Otro"])
        nota_perdida = st.text_input("Nota (opcional):")
        btn_perdida = st.form_submit_button("Guardar Pérdida")

    if btn_perdida:
        supabase.table("perdida").insert({
            "producto_id": opciones_productos[prod_perdida]["id"],
            "cantidad": cant_perdida,
            "causa": causa_perdida,
            "nota": nota_perdida
        }).execute()
        st.success("✅ Pérdida registrada correctamente.")
        st.rerun()   

    p_res = supabase.table("perdida").select("fecha, cantidad, causa, nota, productos(nombre)").order("fecha", desc=True).execute().data
    if p_res:
        df_p = pd.DataFrame([{"Fecha": x["fecha"][:10], "Producto": x["productos"]["nombre"], "Cant.": x["cantidad"], "Causa": x["causa"], "Nota": x["nota"]} for x in p_res])
        st.dataframe(df_p, use_container_width=True, hide_index=True)  
    st.divider()
    st.subheader("🏠 Registrar Retiro (Casa / Dueña)")

    with st.form("form_retiro"):
        tipo_retiro = st.selectbox("¿Qué retira?", ["Dinero", "Mercaderia"])
        monto_retiro = st.number_input("Monto en S/ (si es Dinero):", min_value=0.0, step=1.0)
        prod_retiro = st.selectbox("Producto (si es Producto):", list(opciones_productos.keys()))
        cant_retiro = st.number_input("Cantidad (si es Producto):", min_value=0.0, value=1.0, step=0.5)
        nota_retiro = st.text_input("Nota (ej. Almuerzo de la casa):")
        btn_retiro = st.form_submit_button("Guardar Retiro")

    if btn_retiro:
        datos = {
            "tipo": tipo_retiro,
            "producto_id": None if tipo_retiro == "Dinero" else opciones_productos[prod_retiro]["id"],
            "cantidad": None if tipo_retiro == "Dinero" else cant_retiro,
            "monto": monto_retiro if tipo_retiro == "Dinero" else (cant_retiro * opciones_productos[prod_retiro]["precio_venta"]),
            "nota": nota_retiro
        }
        supabase.table("retiros").insert(datos).execute()
        st.rerun()

    r_res = supabase.table("retiros").select("fecha, tipo, monto, cantidad, nota, productos(nombre)").order("fecha", desc=True).execute().data
    if r_res:
        df_r = pd.DataFrame([{
            "Fecha": x["fecha"][:10], "Tipo": x["tipo"],
            "Detalle": f"S/ {x['monto']}" if x["tipo"] == "Dinero" else f"{x['cantidad']}x {x['productos']['nombre'] if x['productos'] else ''}",
            "Nota": x["nota"]
        } for x in r_res])
        st.dataframe(df_r, use_container_width=True, hide_index=True)  
elif st.session_state.pagina == "ia":
    st.subheader("🤖 Escáner de Cuaderno (IA)")
    st.write("Toma o sube una foto del cuaderno. La IA leerá las ventas y tú solo confirmas.")

    modo_foto = st.radio("¿Cómo quieres subir la foto?", ["📸 Tomar foto", "📁 Subir de galería"], horizontal=True)
    if "Tomar" in modo_foto:
        foto = st.camera_input("Apunta al cuaderno y toma la foto:")
    else:
        foto = st.file_uploader("Elige la foto de tu galería:", type=["jpg", "jpeg", "png"])

    if foto is not None:
        img = Image.open(foto)
        st.image(img, use_container_width=True)

        if st.button("🔍 Leer cuaderno con IA", use_container_width=True):
            with st.spinner("Leyendo la letra del cuaderno..."):
                try:
                    clientes_ia = supabase.table("clientes").select("id, alias").execute().data
                    lista_prods = [p["nombre"] for p in respuesta.data]
                    lista_clis = [c["alias"] for c in clientes_ia]

                    prompt = f"""
                    Eres el asistente de una bodega en Perú. Lee las ventas o fiados escritos a mano en esta foto.
                    Productos de la bodega: {lista_prods}
                    Clientes registrados: {lista_clis}

                    Devuelve SOLO un JSON válido (sin texto extra ni comillas invertidas) con una lista de objetos:
                    [
                      {{
                        "producto": "nombre más parecido de la lista de productos",
                        "total": 5.00,
                        "tipo_venta": "Contado" o "Fiado",
                        "cliente": "nombre más parecido de la lista de clientes o Ninguno",
                        "metodo_pago": "Efectivo", "Yape", "Plin" o "Pendiente"
                      }}
                    ]
                    Si es Fiado, metodo_pago debe ser "Pendiente". Si no dice cliente, pon "Ninguno".
                    """

                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                    res = client.models.generate_content(model="gemini-3.5-flash-lite", contents=[prompt, img])
                    texto = res.text.strip().replace("```json", "").replace("```", "").strip()
                    st.session_state["ventas_ia"] = json.loads(texto)
                except Exception as e:
                    st.error(f"Error al leer la foto: {e}")

    if "ventas_ia" in st.session_state and st.session_state["ventas_ia"]:
        st.write("### ✏️ Revisa y corrige si hace falta:")
        df_edit = st.data_editor(pd.DataFrame(st.session_state["ventas_ia"]), use_container_width=True, num_rows="dynamic")

        if st.button("✅ Confirmar y Guardar en la Bodega", type="primary", use_container_width=True):
            prods_map = {p["nombre"].lower(): p for p in respuesta.data}
            clis_data = supabase.table("clientes").select("id, alias").execute().data
            clis_map = {c["alias"].lower(): c["id"] for c in clis_data}
            guardadas = 0

            for _, fila in df_edit.iterrows():
                prod_nom = str(fila.get("producto", "")).strip().lower()
                prod = prods_map.get(prod_nom)
                if not prod:
                    st.warning(f"⚠️ No encontré el producto '{fila.get('producto')}' en tu inventario. Se omitió.")
                    continue

                total = float(fila.get("total", 0))
                tipo_v = str(fila.get("tipo_venta", "Contado")).strip()
                cli_nom = str(fila.get("cliente", "Ninguno")).strip().lower()
                cli_id = clis_map.get(cli_nom)
                metodo = "Pendiente" if tipo_v == "Fiado" else str(fila.get("metodo_pago", "Efectivo")).strip()

                res_v = supabase.table("ventas").insert({
                    "cliente_id": cli_id,
                    "tipo_venta": tipo_v,
                    "metodo_pago": metodo,
                    "pagado": (tipo_v == "Contado"),
                    "total": total
                }).execute()

                precio_u = float(prod["precio_venta"])
                cant_final = round(total / precio_u, 3) if precio_u > 0 else 1
                supabase.table("detalle_ventas").insert({
                    "venta_id": res_v.data[0]["id"],
                    "producto_id": prod["id"],
                    "cantidad": cant_final,
                    "precio_unitario": precio_u,
                    "subtotal": total
                }).execute()
                guardadas += 1

            st.success(f"🎉 ¡Se guardaron {guardadas} ventas automáticamente!")
            del st.session_state["ventas_ia"]

