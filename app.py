import io
import streamlit as st
import segno

st.set_page_config(page_title="Generatore QR Code", page_icon="📱", layout="centered")

st.title("📱 Generatore QR Code")
st.write("Crea codici QR puliti in formato PNG o SVG, senza pubblicità né tracking.")

# Scelta della modalità tramite tab (comode da smartphone)
tab_testo, tab_wifi = st.tabs(["🔗 Testo / URL", "📶 Wi-Fi"])

qr = None
nome_file_default = "mio_qr"

with tab_testo:
    dati = st.text_area("Inserisci il testo o l'URL", placeholder="https://...")
    if dati.strip():
        qr = segno.make(dati.strip(), error="M")
        nome_file_default = "qr_link"

with tab_wifi:
    ssid = st.text_input("Nome della rete (SSID)")
    password = st.text_input("Password", type="password")
    sicurezza = st.selectbox("Tipo di sicurezza", ["WPA", "WEP", "nopass"], index=0)
    nascosta = st.checkbox("Rete nascosta")

    if ssid.strip():
        qr = segno.helpers.make_wifi(
            ssid=ssid.strip(),
            password=password if sicurezza != "nopass" else None,
            security=sicurezza,
            hidden=nascosta,
        )
        nome_file_default = f"wifi_{ssid.strip().replace(' ', '_')}"

st.divider()

# Opzioni di esportazione
col1, col2 = st.columns(2)
with col1:
    formato = st.radio("Formato file", ["png", "svg"], horizontal=True)
with col2:
    livello_errore = st.select_slider(
        "Correzione errore",
        options=["L", "M", "Q", "H"],
        value="M",
        help="L (7%), M (15%), Q (25%), H (30% - ideale per stampe o loghi)",
    )

# Rigenera con il livello di errore scelto se necessario
if qr is not None:
    # Mostra l'anteprima in memoria (usiamo sempre PNG per la preview a schermo)
    buffer_preview = io.BytesIO()
    qr.save(buffer_preview, kind="png", scale=10, border=4)
    st.image(buffer_preview.getvalue(), caption="Anteprima QR Code", use_container_width=True)

    # Prepara il file per il download nel formato scelto dall'utente
    buffer_download = io.BytesIO()
    mime_type = "image/png" if formato == "png" else "image/svg+xml"
    qr.save(buffer_download, kind=formato, scale=10, border=4)

    nome_file = st.text_input("Nome file (senza estensione)", value=nome_file_default)
    st.download_button(
        label=f"⬇️ Scarica {formato.upper()}",
        data=buffer_download.getvalue(),
        file_name=f"{nome_file.strip() or 'qr_code'}.{formato}",
        mime=mime_type,
        use_container_width=True,
    )
else:
    st.info("Compila uno dei campi sopra per generare il codice QR.")
