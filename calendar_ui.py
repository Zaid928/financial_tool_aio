import streamlit as st
import pandas as pd
import datetime
import streamlit.components.v1 as components
import json

class CalendarUI:
    def __init__(self):
        if "calendar_notes" not in st.session_state:
            st.session_state.calendar_notes = pd.DataFrame(
                columns=["DateTime", "Title", "Description"]
            )

    def render(self):
        st.subheader("🗓 Calendar & Alerts (Live Sound, CSV Import/Export)")

        # ---------- CSV IMPORT (user-controlled) ----------
        st.markdown("### 📂 Import Notes from CSV")
        if st.checkbox("Enable CSV Import"):
            up = st.file_uploader("Upload CSV (columns: DateTime, Title, Description)", type=["csv"])
            if up is not None:
                try:
                    df = pd.read_csv(up)
                    # robust parse; accept both 'YYYY-MM-DD HH:MM' and ISO
                    df["DateTime"] = pd.to_datetime(df["DateTime"], errors="coerce")
                    if not all(c in df.columns for c in ["DateTime", "Title", "Description"]):
                        st.error("CSV must have columns: DateTime, Title, Description")
                    else:
                        df = df.dropna(subset=["DateTime", "Title"]).copy()
                        df["Title"] = df["Title"].astype(str)
                        df["Description"] = df["Description"].astype(str)
                        # merge + de-dupe on (DateTime, Title)
                        merged = pd.concat([st.session_state.calendar_notes, df], ignore_index=True)
                        merged = merged.drop_duplicates(subset=["DateTime", "Title"], keep="last")
                        st.session_state.calendar_notes = merged.sort_values("DateTime").reset_index(drop=True)
                        st.success("✅ Notes imported.")
                except Exception as e:
                    st.error(f"Error reading CSV: {e}")

        # ---------- PREP EVENTS FOR CALENDAR & ALERTS ----------
        # Build events (for calendar) and alerts (for JS timer)
        events, alerts = [], []
        for _, r in st.session_state.calendar_notes.iterrows():
            # local "YYYY-MM-DDTHH:MM" (no timezone) so JS treats as local time
            start_str = pd.to_datetime(r["DateTime"]).strftime("%Y-%m-%dT%H:%M")
            title = str(r["Title"])
            desc = str(r.get("Description", ""))
            events.append({"title": title, "start": start_str})
            alerts.append({
                "id": f"{title}|{start_str}",
                "start": start_str,
                "title": title,
                "description": desc
            })

        events_json = json.dumps(events)
        alerts_json = json.dumps(alerts)

        # ---------- FULLCALENDAR + IMPROVED SOUND SYSTEM ----------
        html = f"""
        <link href="https://cdn.jsdelivr.net/npm/fullcalendar@5.11.3/main.min.css" rel="stylesheet">
        <script src="https://cdn.jsdelivr.net/npm/fullcalendar@5.11.3/main.min.js"></script>

        <style>
          @keyframes gradientFlow {{
            0% {{ background-position: 0% 50%; }}
            50% {{ background-position: 100% 50%; }}
            100% {{ background-position: 0% 50%; }}
          }}
          .fc-button {{
            background: linear-gradient(270deg, #667eea, #764ba2, #6dd5ed, #764ba2);
            background-size: 600% 600%;
            animation: gradientFlow 6s ease infinite;
            border: none;
            color: #fff;
            padding: 6px 14px;
            border-radius: 8px;
            font-weight: 700;
            transition: all 0.2s ease-in-out;
          }}
          .fc-button:hover {{
            transform: translateY(-2px) scale(1.03);
            box-shadow: 0 4px 12px rgba(118, 75, 162, 0.4);
          }}
          .sound-controls {{
            margin: 6px 0 10px;
            display: flex;
            gap: 10px;
            align-items: center;
          }}
          .enable-sound-btn {{
            padding: 8px 14px;
            border: none;
            border-radius: 10px;
            font-weight: 700;
            color: #fff;
            cursor: pointer;
            background: linear-gradient(90deg, #00c6ff, #0072ff);
            transition: all 0.3s ease;
          }}
          .enable-sound-btn:hover {{
            transform: translateY(-1px);
            box-shadow: 0 4px 8px rgba(0, 114, 255, 0.3);
          }}
          .enable-sound-btn[disabled] {{
            opacity: 0.7; 
            cursor: default;
            background: linear-gradient(90deg, #4caf50, #45a049);
          }}
          .test-sound-btn {{
            padding: 6px 12px;
            border: 2px solid #ff6b6b;
            border-radius: 8px;
            background: transparent;
            color: #ff6b6b;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
          }}
          .test-sound-btn:hover {{
            background: #ff6b6b;
            color: white;
          }}
          .test-sound-btn[disabled] {{
            opacity: 0.5;
            cursor: not-allowed;
          }}
          .sound-status {{
            font-size: 12px;
            color: #666;
            font-style: italic;
          }}
          .alert-toast {{
            position: fixed;
            bottom: 18px; right: 18px;
            background: linear-gradient(135deg, #fff8e1, #ffecb3);
            border-left: 6px solid #f59e0b;
            padding: 14px 16px;
            border-radius: 12px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.15);
            font-weight: 600;
            z-index: 9999;
            white-space: pre-line;
            max-width: 300px;
            animation: slideIn 0.3s ease-out;
          }}
          @keyframes slideIn {{
            from {{
              transform: translateX(100%);
              opacity: 0;
            }}
            to {{
              transform: translateX(0);
              opacity: 1;
            }}
          }}
          .debug-info {{
            background: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 6px;
            padding: 8px;
            margin: 10px 0;
            font-family: monospace;
            font-size: 11px;
            color: #495057;
          }}
        </style>

        <div class="sound-controls">
          <button id="enableSound" class="enable-sound-btn">🔔 Enable Sound</button>
          <button id="testSound" class="test-sound-btn" disabled>🎵 Test Sound</button>
          <span id="soundStatus" class="sound-status">Click to enable sound alerts</span>
        </div>
        <div id="debugInfo" class="debug-info" style="display: none;"></div>
        <div id="calendar"></div>

        <script>
          document.addEventListener('DOMContentLoaded', function() {{
            // Debug function
            function debug(msg) {{
              console.log('[Calendar Debug]:', msg);
              const debugEl = document.getElementById('debugInfo');
              if (debugEl.style.display !== 'none') {{
                debugEl.innerHTML += new Date().toLocaleTimeString() + ': ' + msg + '<br>';
              }}
            }}

            // Initialize calendar
            const calendarEl = document.getElementById('calendar');
            const calendar = new FullCalendar.Calendar(calendarEl, {{
              initialView: 'timeGridWeek',
              headerToolbar: {{
                left: 'prev,next today',
                center: 'title',
                right: 'dayGridMonth,timeGridWeek,timeGridDay'
              }},
              events: {events_json}
            }});
            calendar.render();
            debug('Calendar rendered successfully');

            // Sound system variables
            let soundEnabled = false;
            let audioContext = null;
            const enableBtn = document.getElementById('enableSound');
            const testBtn = document.getElementById('testSound');
            const statusEl = document.getElementById('soundStatus');

            // Create audio context and play sound function
            async function initAudioContext() {{
              try {{
                audioContext = new (window.AudioContext || window.webkitAudioContext)();
                debug('Audio context created successfully');
                return true;
              }} catch (e) {{
                debug('Failed to create audio context: ' + e.message);
                return false;
              }}
            }}

            function playAlertSound(frequency = 800, duration = 0.5, volume = 0.3) {{
              if (!soundEnabled || !audioContext) {{
                debug('Sound not enabled or no audio context');
                return;
              }}

              try {{
                // Resume audio context if suspended
                if (audioContext.state === 'suspended') {{
                  audioContext.resume();
                }}

                const oscillator = audioContext.createOscillator();
                const gainNode = audioContext.createGain();
                
                oscillator.connect(gainNode);
                gainNode.connect(audioContext.destination);
                
                oscillator.frequency.value = frequency;
                oscillator.type = 'sine';
                
                // Create a pleasant fade-out effect
                gainNode.gain.setValueAtTime(volume, audioContext.currentTime);
                gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + duration);
                
                oscillator.start(audioContext.currentTime);
                oscillator.stop(audioContext.currentTime + duration);
                
                debug('Alert sound played successfully');
              }} catch (e) {{
                debug('Error playing sound: ' + e.message);
              }}
            }}

            function playTestSound() {{
              // Play a more pleasant test sound sequence
              playAlertSound(523, 0.2, 0.2); // C note
              setTimeout(() => playAlertSound(659, 0.2, 0.2), 200); // E note
              setTimeout(() => playAlertSound(784, 0.3, 0.2), 400); // G note
            }}

            // Enable sound button handler
            enableBtn.addEventListener('click', async () => {{
              debug('Enable sound button clicked');
              statusEl.textContent = 'Initializing audio...';
              
              const success = await initAudioContext();
              if (success) {{
                // Play a test sound to unlock audio
                try {{
                  playAlertSound(800, 0.1, 0.1);
                  soundEnabled = true;
                  enableBtn.textContent = '✅ Sound Enabled';
                  enableBtn.disabled = true;
                  testBtn.disabled = false;
                  statusEl.textContent = 'Sound alerts are now active!';
                  statusEl.style.color = '#28a745';
                  debug('Sound enabled successfully');
                }} catch (e) {{
                  statusEl.textContent = 'Sound initialization failed';
                  statusEl.style.color = '#dc3545';
                  debug('Sound enable failed: ' + e.message);
                }}
              }} else {{
                statusEl.textContent = 'Your browser does not support audio';
                statusEl.style.color = '#dc3545';
              }}
            }});

            // Test sound button handler
            testBtn.addEventListener('click', () => {{
              debug('Test sound button clicked');
              playTestSound();
            }});

            // Live alerts system
            const alerts = {alerts_json};
            window.triggeredAlerts = window.triggeredAlerts || {{}};

            function nowLocalMinuteStr() {{
              const n = new Date();
              const yyyy = n.getFullYear();
              const mm = String(n.getMonth() + 1).padStart(2, '0');
              const dd = String(n.getDate()).padStart(2, '0');
              const hh = String(n.getHours()).padStart(2, '0');
              const mi = String(n.getMinutes()).padStart(2, '0');
              return `${{yyyy}}-${{mm}}-${{dd}}T${{hh}}:${{mi}}`;
            }}

            function toast(msg) {{
              const existingToasts = document.querySelectorAll('.alert-toast');
              existingToasts.forEach(t => t.remove());
              
              const t = document.createElement('div');
              t.className = 'alert-toast';
              t.innerHTML = msg.replace('\\n', '<br>');
              document.body.appendChild(t);
              
              setTimeout(() => {{
                if (t.parentNode) {{
                  t.style.animation = 'slideIn 0.3s ease-out reverse';
                  setTimeout(() => t.remove(), 300);
                }}
              }}, 6000);
            }}

            function checkAlerts() {{
              const nowStr = nowLocalMinuteStr();
              debug('Checking alerts for time: ' + nowStr);
              
              alerts.forEach(a => {{
                if (a.start === nowStr && !window.triggeredAlerts[a.id]) {{
                  window.triggeredAlerts[a.id] = true;
                  debug('Triggering alert: ' + a.title);
                  
                  if (soundEnabled) {{
                    playAlertSound(800, 1.0, 0.3);
                    debug('Alert sound triggered');
                  }}
                  
                  const alertMsg = `⏰ ${{a.title}}\\n${{a.description}}`;
                  toast(alertMsg);
                }}
              }});
            }}

            // Check alerts every second
            setInterval(checkAlerts, 1000);
            debug('Alert system initialized');

            // Show debug info on double-click
            document.addEventListener('dblclick', () => {{
              const debugEl = document.getElementById('debugInfo');
              debugEl.style.display = debugEl.style.display === 'none' ? 'block' : 'none';
            }});
          }});
        </script>
        """
        components.html(html, height=750)

        # ---------- ADD NOTE FORM ----------
        st.markdown("### ➕ Add a New Note / Alert")
        with st.form("add_note_form"):
            date_input = st.date_input("Select Date")	
            time_input = st.time_input("Select Time")
            title = st.text_input("Note/Alert Title")
            description = st.text_area("Description")
            submitted = st.form_submit_button("Add Note")

            if submitted and title.strip():
                combined_dt = datetime.datetime.combine(date_input, time_input)
                new_note = pd.DataFrame([{
                    "DateTime": combined_dt,
                    "Title": title.strip(),
                    "Description": description.strip()
                }])
                st.session_state.calendar_notes = (
                    pd.concat([st.session_state.calendar_notes, new_note], ignore_index=True)
                      .drop_duplicates(subset=["DateTime", "Title"], keep="last")
                      .sort_values("DateTime").reset_index(drop=True)
                )
                st.success(f"✅ Note added for {combined_dt.strftime('%d %B %Y %I:%M %p')}")

        # ---------- NOTES TABLE ----------
        st.markdown("### 📋 Notes & Alerts")
        if not st.session_state.calendar_notes.empty:
            st.dataframe(
                st.session_state.calendar_notes,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No notes yet.")

        # ---------- CSV EXPORT (user-controlled) ----------
        st.markdown("### 💾 Export Notes to CSV")
        if not st.session_state.calendar_notes.empty:
            if st.checkbox("Enable CSV Export"):
                csv_data = st.session_state.calendar_notes.to_csv(index=False)
                st.download_button(
                    label="📥 Download Notes as CSV",
                    data=csv_data,
                    file_name="calendar_notes.csv",
                    mime="text/csv"
                )
        else:
            st.info("No notes available to export.")
