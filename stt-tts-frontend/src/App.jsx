import logoUD from "./assets/ud.png";
import logoPlanestic from "./assets/planestic.png";

import { useState, useRef } from "react";

function App() {
  const [text, setText] = useState("");
  const [status, setStatus] = useState("Listo");
  const [grabando, setGrabando] = useState(false);

  const recognitionRef = useRef(null);

  // 🎤 INICIAR / DETENER GRABACIÓN
  const toggleGrabacion = () => {
    if (!grabando) {
      const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
      recognition.lang = "es-ES";
      recognition.continuous = true;
      recognition.interimResults = false;

      recognition.onresult = (event) => {
        let nuevoTexto = "";

        for (let i = event.resultIndex; i < event.results.length; i++) {
          nuevoTexto += event.results[i][0].transcript + " ";
        }

        // 🔥 ACUMULA TEXTO (NO BORRA)
        setText((prev) => prev + " " + nuevoTexto);
      };

      recognition.onerror = () => {
        setStatus("Error en reconocimiento ❌");
      };

      recognition.onend = () => {
        setGrabando(false);
        setStatus("Grabación detenida");
      };

      recognition.start();
      recognitionRef.current = recognition;

      setGrabando(true);
      setStatus("🎤 Grabando...");
    } else {
      recognitionRef.current.stop();
      setGrabando(false);
      setStatus("Grabación detenida");
    }
  };

  // 🔊 TTS
  const reproducirTexto = () => {
    if (!text) {
      setStatus("Escribe o graba algo primero ⚠️");
      return;
    }

    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = "es-ES";

    setStatus("🔊 Reproduciendo...");
    window.speechSynthesis.speak(speech);

    speech.onend = () => {
      setStatus("Listo ✅");
    };
  };

  // 🧹 LIMPIAR TEXTO
  const limpiarTexto = () => {
    setText("");
  };

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <div style={styles.header}>
  <img src={logoPlanestic} alt="Planestic" style={styles.logo} />

  <div style={styles.divider}></div>

  <img src={logoUD} alt="UD" style={styles.logo} />
</div>

<h1 style={styles.title}>🎙️ STT + TTS</h1>

<p style={styles.subtitle}>
  Speech to Text & Text to Speech
</p>
        <p style={styles.subtitle}>
          Habla, acumula texto y escúchalo
        </p>

        <textarea
          rows="5"
          style={styles.textarea}
          placeholder="Empieza a hablar..."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />

        <div style={styles.buttons}>
          <button
            style={{
              ...styles.recordBtn,
              background: grabando ? "#6a040f" : "#e63946",
            }}
            onClick={toggleGrabacion}
          >
            {grabando ? "⏹ Detener" : "🎤 Grabar"}
          </button>

          <button style={styles.speakBtn} onClick={reproducirTexto}>
            🔊 Escuchar
          </button>
        </div>

        <button style={styles.clearBtn} onClick={limpiarTexto}>
          🧹 Limpiar texto
        </button>

        <p style={styles.status}>{status}</p>
      </div>
    </div>
  );
}

// 🎨 ESTILOS
const styles = {
header: {
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  marginBottom: "15px",
},

logo: {
  width: "90px",
  height: "90px",
  objectFit: "contain",
},

divider: {
  width: "2px",
  height: "70px",
  backgroundColor: "#ccc",
  margin: "0 15px",
},


  container: {
    height: "100vh",
    background: "linear-gradient(135deg, #1d3557, #457b9d)",
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    fontFamily: "Segoe UI, sans-serif",
  },
  card: {
    background: "white",
    padding: "30px",
    borderRadius: "15px",
    width: "480px",
    boxShadow: "0 10px 30px rgba(0,0,0,0.2)",
    textAlign: "center",
  },
  title: {
    fontSize: "22px",
  },
  subtitle: {
    color: "#666",
    fontSize: "14px",
    marginBottom: "20px",
  },
  textarea: {
    width: "100%",
    padding: "10px",
    borderRadius: "8px",
    border: "1px solid #ccc",
    fontSize: "14px",
    resize: "none",
  },
  buttons: {
    marginTop: "15px",
    display: "flex",
    justifyContent: "space-between",
  },
  recordBtn: {
    flex: 1,
    marginRight: "5px",
    padding: "10px",
    color: "white",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer",
    fontWeight: "bold",
  },
  speakBtn: {
    flex: 1,
    marginLeft: "5px",
    padding: "10px",
    background: "#1d3557",
    color: "white",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer",
    fontWeight: "bold",
  },
  clearBtn: {
    marginTop: "10px",
    padding: "8px",
    width: "100%",
    background: "#adb5bd",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer",
  },
  status: {
    marginTop: "10px",
    fontSize: "14px",
  },
};

export default App;