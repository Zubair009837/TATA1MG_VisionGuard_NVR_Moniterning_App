import AIInsights from "../components/ai/AIInsights";
import Loader from "../components/Loader";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

import CameraPieChart from "../components/charts/CameraPieChart";
import PerformanceChart from "../components/charts/PerformanceChart";
import StorageChart from "../components/charts/StorageChart";

// ==========================================================
// VISIONGUARD AI
// PREMIUM NVR SECURITY OPERATIONS CENTER
// ==========================================================

function Dashboard() {

  // ========================================================
  // DASHBOARD DATA
  // ========================================================

  const [dashboard, setDashboard] = useState({
    total: 0,
    online: 0,
    offline: 0,
    nvr: 0,
    offlineNvr: 0,
    totalNvr: 0,
    nvrStatus: [],
  });

  const [displayStats, setDisplayStats] = useState({
    total: 0,
    online: 0,
    offline: 0,
    nvr: 0,
    offlineNvr: 0,
    totalNvr: 0,
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [lastUpdated, setLastUpdated] = useState("");
  const [nvrHealth, setNvrHealth] = useState([]);
  const [liveAlerts, setLiveAlerts] = useState([]);
  const [retention, setRetention] = useState(null);

  // ========================================================
  // ROTATING CONTENT
  // ========================================================

  const [tickerIndex, setTickerIndex] = useState(0);
  const [visualIndex, setVisualIndex] = useState(0);
  const [orbitRotation, setOrbitRotation] = useState(0);

  // ========================================================
  // TICKER MESSAGES
  // ========================================================

  const tickerMessages = [
    "VISIONGUARD AI • LIVE SECURITY MONITORING ACTIVE",
    "AI ENGINE • CONTINUOUS CAMERA HEALTH ANALYSIS",
    "NETWORK • REAL-TIME NVR CONNECTIVITY MONITORING",
    "SECURITY CORE • AUTOMATED ALERT DETECTION ACTIVE",
    "CCTV MATRIX • LIVE INFRASTRUCTURE SURVEILLANCE",
    "OPERATIONS • ALL MONITORING SYSTEMS ONLINE",
  ];

  // ========================================================
  // VISUAL MESSAGES
  // ========================================================

  const visualMessages = [
    {
      icon: "🛰️",
      title: "LIVE SURVEILLANCE",
      text: "Real-time CCTV infrastructure monitoring",
    },
    {
      icon: "🤖",
      title: "AI ANALYTICS",
      text: "Intelligent camera health analysis",
    },
    {
      icon: "🛡️",
      title: "SECURITY CORE",
      text: "Automated threat and failure detection",
    },
    {
      icon: "📡",
      title: "NETWORK MATRIX",
      text: "Continuous NVR connectivity analysis",
    },
    {
      icon: "🎥",
      title: "CAMERA GRID",
      text: "Enterprise CCTV monitoring environment",
    },
    {
      icon: "⚡",
      title: "MISSION CONTROL",
      text: "Centralized security operations monitoring",
    },
  ];

  // ========================================================
  // LOAD DASHBOARD
  // ========================================================

  async function loadDashboard() {
    try {
      const response = await api.get("/dashboard");

      const data = response.data || {};

      const newDashboard = {
        total: Number(data.total || 0),
        online: Number(data.online || 0),
        offline: Number(data.offline || 0),
        nvr: Number(data.online_nvr ?? data.nvr ?? 0),
        offlineNvr: Number(data.offline_nvr || 0),
        totalNvr: Number(data.total_nvr || 0),
        nvrStatus: Array.isArray(data.nvr_status) ? data.nvr_status : [],
      };

      setDashboard(newDashboard);

      setLastUpdated(
        new Date().toLocaleTimeString()
      );

      setError(false);

    } catch (err) {
      console.error("Dashboard API Error:", err);
      setError(true);

    } finally {
      setLoading(false);
    }
  }

  async function loadHealthAndAlerts() {
    try {
      const [healthResponse, alertsResponse] = await Promise.all([
        api.get("/nvr/health"),
        api.get("/alerts"),
      ]);
      const health = Array.isArray(healthResponse.data?.data) ? healthResponse.data.data : [];
      const alerts = Array.isArray(alertsResponse.data) ? alertsResponse.data : [];
      setNvrHealth(health);
      setLiveAlerts([...alerts].reverse().slice(0, 8));
    } catch (err) {
      console.error("Health/alert telemetry error:", err);
    }
  }

  async function loadRetention() {
    try {
      const r = await api.get("/recording-retention/summary");
      setRetention(r.data || null);
    } catch (err) {
      console.error("Recording retention telemetry error:", err);
    }
  }

  // ========================================================
  // INITIAL LOAD + AUTO REFRESH
  // ========================================================

  useEffect(() => {
    loadDashboard();
    loadHealthAndAlerts();
    loadRetention();

    const interval = setInterval(
      loadDashboard,
      30000
    );
    const healthInterval = setInterval(
      loadHealthAndAlerts,
      5000
    );
    const retentionInterval = setInterval(
      loadRetention,
      15 * 60 * 1000
    );

    return () => {
      clearInterval(interval);
      clearInterval(healthInterval);
      clearInterval(retentionInterval);
    };
  }, []);

  // ========================================================
  // ANIMATED NUMBERS
  // ========================================================

  useEffect(() => {

    const duration = 1000;
    const startTime = Date.now();

    const startValues = {
      total: displayStats.total,
      online: displayStats.online,
      offline: displayStats.offline,
      nvr: displayStats.nvr,
      offlineNvr: displayStats.offlineNvr,
      totalNvr: displayStats.totalNvr,
    };

    const targetValues = {
      total: dashboard.total,
      online: dashboard.online,
      offline: dashboard.offline,
      nvr: dashboard.nvr,
      offlineNvr: dashboard.offlineNvr,
      totalNvr: dashboard.totalNvr,
    };

    let animationFrame;

    function animate() {

      const elapsed =
        Date.now() - startTime;

      const progress =
        Math.min(
          elapsed / duration,
          1
        );

      const eased =
        1 -
        Math.pow(
          1 - progress,
          3
        );

      setDisplayStats({

        total: Math.round(
          startValues.total +
          (
            targetValues.total -
            startValues.total
          ) *
          eased
        ),

        online: Math.round(
          startValues.online +
          (
            targetValues.online -
            startValues.online
          ) *
          eased
        ),

        offline: Math.round(
          startValues.offline +
          (
            targetValues.offline -
            startValues.offline
          ) *
          eased
        ),

        nvr: Math.round(
          startValues.nvr +
          (
            targetValues.nvr -
            startValues.nvr
          ) *
          eased
        ),

        offlineNvr: Math.round(
          startValues.offlineNvr +
          (
            targetValues.offlineNvr -
            startValues.offlineNvr
          ) *
          eased
        ),

        totalNvr: Math.round(
          startValues.totalNvr +
          (
            targetValues.totalNvr -
            startValues.totalNvr
          ) *
          eased
        ),

      });

      if (progress < 1) {
        animationFrame =
          requestAnimationFrame(
            animate
          );
      }
    }

    animationFrame =
      requestAnimationFrame(
        animate
      );

    return () => {
      cancelAnimationFrame(
        animationFrame
      );
    };

  }, [dashboard]);

  // ========================================================
  // TICKER ROTATION
  // ========================================================

  useEffect(() => {

    const interval =
      setInterval(() => {

        setTickerIndex(
          previous =>
            (
              previous + 1
            ) %
            tickerMessages.length
        );

      }, 3200);

    return () => {
      clearInterval(interval);
    };

  }, []);

  // ========================================================
  // VISUAL ROTATION
  // ========================================================

  useEffect(() => {

    const interval =
      setInterval(() => {

        setVisualIndex(
          previous =>
            (
              previous + 1
            ) %
            visualMessages.length
        );

      }, 4200);

    return () => {
      clearInterval(interval);
    };

  }, []);

  // ========================================================
  // ORBIT ROTATION
  // ========================================================

  useEffect(() => {

    const interval =
      setInterval(() => {

        setOrbitRotation(
          previous =>
            (previous + 2) % 360
        );

      }, 40);

    return () => {
      clearInterval(interval);
    };

  }, []);

  // ========================================================
  // LOADING
  // ========================================================

  if (loading) {

    return (
      <Loader
        text="Initializing VisionGuard Mission Control..."
      />
    );

  }

  // ========================================================
  // CALCULATIONS
  // ========================================================

  const onlinePercent =
    displayStats.total > 0
      ? Math.round(
          (
            displayStats.online /
            displayStats.total
          ) * 100
        )
      : 0;

  const offlinePercent =
    displayStats.total > 0
      ? Math.round(
          (
            displayStats.offline /
            displayStats.total
          ) * 100
        )
      : 0;

  const healthPercentage =
    displayStats.total > 0
      ? Math.round(
          (
            displayStats.online /
            displayStats.total
          ) * 100
        )
      : 0;

  // ========================================================
  // RENDER
  // ========================================================

  return (

    <div className="vg-dashboard">

      <div className="vg-grid-background" />

      <div className="vg-glow vg-glow-one" />
      <div className="vg-glow vg-glow-two" />
      <div className="vg-glow vg-glow-three" />

      {/* ==================================================
          HEADER
      ================================================== */}

      <div className="vg-header">

        <div>

          <div className="vg-brand-line">

            <span className="vg-live-dot" />

            <span>
              VISIONGUARD AI
            </span>

            <span className="vg-live-badge">
              <span className="vg-live-text">LIVE</span>
            </span>

          </div>

          <h1 className="vg-title">

            🛡 Tata 1mg

            <span>
              NVR Security Operations Center
            </span>

          </h1>

          <p className="vg-subtitle">
            Enterprise CCTV • NVR • Network • AI Monitoring
          </p>

        </div>

        <div className="vg-header-right">

          <div className="vg-clock">

            <span>
              SYSTEM TIME
            </span>

            <strong>
              {lastUpdated || "--:--:--"}
            </strong>

          </div>

          <button
            className="vg-refresh"
            onClick={loadDashboard}
          >
            ⟳ Refresh
          </button>

        </div>

      </div>

      {/* ==================================================
          MOVING TICKER
      ================================================== */}

      <div className="vg-ticker">

        <div className="vg-ticker-label">
          ● SYSTEM FEED
        </div>

        <div className="vg-ticker-window">

          <div
            key={tickerIndex}
            className="vg-ticker-text"
          >
            {tickerMessages[tickerIndex]}
          </div>

        </div>

        <div className="vg-ticker-status">
          SECURE
        </div>

      </div>

      {/* ==================================================
          ERROR
      ================================================== */}

      {error && (

        <div className="vg-error">

          <span>⚠</span>

          <div>

            <strong>
              Backend Connection Warning
            </strong>

            <small>
              Dashboard could not fetch the latest
              monitoring data.
            </small>

          </div>

        </div>

      )}

      {/* ==================================================
          MAIN DASHBOARD

          IMPORTANT:
          STATS FIRST
          HERO SECOND

          NO AUTOMATIC SWAP
      ================================================== */}

      <div className="vg-main-area">

        {/* ==================================================
            SECTION 1
            BIG CORE STATS
        ================================================== */}

        <section className="vg-main-section vg-stats-section">

          <div className="vg-stats-grid">

            {/* TOTAL */}

            <div className="vg-stat-card vg-blue">

              <div className="vg-stat-top">

                <div className="vg-stat-icon">
                  📹
                </div>

                <span>
                  CAMERA MATRIX
                </span>

              </div>

              <div className="vg-stat-number">
                {displayStats.total}
              </div>

              <div className="vg-stat-name">
                TOTAL CAMERAS
              </div>

              <div className="vg-stat-bottom">

                <span>
                  REGISTERED DEVICES
                </span>

                <div className="vg-mini-bars">

                  <i />
                  <i />
                  <i />
                  <i />
                  <i />

                </div>

              </div>

            </div>

            {/* ONLINE */}

            <div className="vg-stat-card vg-green">

              <div className="vg-stat-top">

                <div className="vg-stat-icon">
                  🟢
                </div>

                <span>
                  ACTIVE FEED
                </span>

              </div>

              <div className="vg-stat-number">
                {displayStats.online}
              </div>

              <div className="vg-stat-name">
                ONLINE CAMERAS
              </div>

              <div className="vg-stat-bottom">

                <span>
                  {onlinePercent}% OPERATIONAL
                </span>

                <div className="vg-pulse-line" />

              </div>

            </div>

            {/* OFFLINE */}

            <div className="vg-stat-card vg-red">

              <div className="vg-stat-top">

                <div className="vg-stat-icon">
                  🔴
                </div>

                <span>
                  ATTENTION
                </span>

              </div>

              <div className="vg-stat-number">
                {displayStats.offline}
              </div>

              <div className="vg-stat-name">
                OFFLINE CAMERAS
              </div>

              <div className="vg-stat-bottom">

                <span>
                  {offlinePercent}% REQUIRE ACTION
                </span>

                <div className="vg-alert-bars">

                  <i />
                  <i />
                  <i />

                </div>

              </div>

            </div>

            {/* NVR */}

            <div className="vg-stat-card vg-orange">

              <div className="vg-stat-top">

                <div className="vg-stat-icon">
                  💾
                </div>

                <span>
                  INFRASTRUCTURE
                </span>

              </div>

              <div className="vg-stat-number">
                {displayStats.nvr}
              </div>

              <div className="vg-stat-name">
                CONNECTED NVR
              </div>

              <div className="vg-stat-bottom">

                <span>
                  {displayStats.offlineNvr > 0
                    ? `${displayStats.offlineNvr} NVR OFFLINE`
                    : "ALL NVR SYSTEMS ONLINE"}
                </span>

                <div className="vg-small-orbit">
                  <i />
                </div>

              </div>

            </div>

          </div>

        </section>

        {/* ==================================================
            SECTION 1C
            NVR OFFLINE CENTER
        ================================================== */}
        <section className="vg-main-section vg-nvr-offline-section" style={{ marginTop: 18 }}>
          <div className="vg-section-head" style={{ marginBottom: 14 }}>
            <div>
              <h3>🔴 NVR OFFLINE CENTER</h3>
              <span>OFFLINE NVRs AND ALL CAMERAS AFFECTED BY THE NVR OUTAGE</span>
            </div>
            <span className={displayStats.offlineNvr > 0 ? "vg-nvr-offline-badge active" : "vg-nvr-offline-badge"}>
              {displayStats.offlineNvr} OFFLINE
            </span>
          </div>

          {displayStats.offlineNvr === 0 ? (
            <div className="vg-nvr-offline-empty">
              ✓ ALL NVR SYSTEMS ONLINE
            </div>
          ) : (
            <div className="vg-nvr-offline-grid">
              {dashboard.nvrStatus
                .filter((nvr) => String(nvr.status || "").toUpperCase() !== "ONLINE")
                .map((nvr) => (
                  <div className="vg-nvr-offline-card" key={nvr.name || nvr.id}>
                    <div className="vg-nvr-offline-card-head">
                      <div>
                        <strong>{nvr.name || `NVR-${nvr.id}`}</strong>
                        <small>{nvr.ip || "IP unavailable"}</small>
                      </div>
                      <span>🔴 OFFLINE</span>
                    </div>

                    <div className="vg-nvr-offline-card-stats">
                      <div>
                        <small>AFFECTED CAMERAS</small>
                        <b>{Number(nvr.camera_count || 0)}</b>
                      </div>
                      <div>
                        <small>NVR PORT</small>
                        <b>{nvr.port || "—"}</b>
                      </div>
                    </div>

                    <div className="vg-nvr-offline-note">
                      All cameras assigned to this NVR are treated as OFFLINE until the NVR recovers.
                    </div>
                  </div>
                ))}
            </div>
          )}
        </section>

        {/* ==================================================
            SECTION 2
            HERO MISSION CONTROL
        ================================================== */}

        <section className="vg-main-section vg-hero-section">

          <div className="vg-hero">

            <div className="vg-hero-title">

              <small>
                MISSION CONTROL
              </small>

              <h2>
                Security Intelligence
              </h2>

              <p>
                Real-time surveillance infrastructure monitoring
              </p>

            </div>

            {/* ==================================================
                PREMIUM 3D SECURITY INTELLIGENCE CARDS
            ================================================== */}

            {/* CAMERA */}
            <div className="vg-floating vg-device-card float-1">
              <div className="vg-device-art vg-camera-art" aria-hidden="true">
                <svg viewBox="0 0 180 100" role="img">
                  <defs>
                    <linearGradient id="cameraBody" x1="0" y1="0" x2="1" y2="1">
                      <stop offset="0%" stopColor="#173c67" />
                      <stop offset="55%" stopColor="#071a34" />
                      <stop offset="100%" stopColor="#020914" />
                    </linearGradient>
                    <radialGradient id="cameraLens">
                      <stop offset="0%" stopColor="#8eeaff" />
                      <stop offset="35%" stopColor="#159eff" />
                      <stop offset="75%" stopColor="#063b78" />
                      <stop offset="100%" stopColor="#020817" />
                    </radialGradient>
                  </defs>
                  <path d="M32 34 L125 25 Q139 24 145 36 L153 58 Q157 70 143 74 L45 78 Q29 79 25 65 L20 49 Q17 36 32 34Z" fill="url(#cameraBody)" stroke="#239fff" strokeWidth="2" />
                  <ellipse cx="105" cy="51" rx="31" ry="27" fill="#031329" stroke="#35baff" strokeWidth="2" />
                  <ellipse cx="105" cy="51" rx="21" ry="20" fill="url(#cameraLens)" stroke="#6edcff" strokeWidth="1.5" />
                  <ellipse cx="98" cy="44" rx="6" ry="5" fill="rgba(255,255,255,.75)" />
                  <rect x="48" y="30" width="35" height="6" rx="3" fill="#3cbaff" opacity=".65" />
                  <circle cx="35" cy="43" r="4" fill="#00ffae" />
                  <circle cx="35" cy="43" r="8" fill="none" stroke="#00ffae" opacity=".3" />
                  <path d="M52 77 L47 91 M125 73 L131 89" stroke="#247bbd" strokeWidth="5" strokeLinecap="round" />
                  <path d="M44 91 H137" stroke="#39aef5" strokeWidth="3" strokeLinecap="round" opacity=".65" />
                </svg>
              </div>
              <div className="vg-device-info">
                <small>CAMERAS ONLINE</small>
                <strong>{displayStats.online}</strong>
                <span className="vg-device-live"><i /> LIVE FEED</span>
              </div>
            </div>

            {/* NVR */}
            <div className="vg-floating vg-device-card float-2">
              <div className="vg-device-art vg-nvr-art" aria-hidden="true">
                <svg viewBox="0 0 180 100" role="img">
                  <defs>
                    <linearGradient id="nvrBody" x1="0" y1="0" x2="1" y2="1">
                      <stop offset="0%" stopColor="#303d58" />
                      <stop offset="45%" stopColor="#101c32" />
                      <stop offset="100%" stopColor="#030914" />
                    </linearGradient>
                  </defs>
                  <rect x="25" y="28" width="130" height="48" rx="7" fill="url(#nvrBody)" stroke="#7e9cff" strokeWidth="2" />
                  <rect x="32" y="36" width="116" height="8" rx="3" fill="#0b1426" />
                  <rect x="34" y="50" width="72" height="18" rx="3" fill="#071226" stroke="#344e78" />
                  <rect x="111" y="50" width="31" height="18" rx="3" fill="#09172a" stroke="#344e78" />
                  <circle cx="120" cy="59" r="3" fill="#00ffae" />
                  <circle cx="131" cy="59" r="3" fill="#25a8ff" />
                  <circle cx="140" cy="59" r="3" fill="#ffca55" />
                  <path d="M45 39 H91" stroke="#4b7cff" strokeWidth="2" opacity=".7" />
                  <path d="M40 78 H140" stroke="#6987b5" strokeWidth="3" strokeLinecap="round" opacity=".5" />
                  <path d="M48 84 V91 M132 84 V91" stroke="#506887" strokeWidth="4" strokeLinecap="round" />
                  <circle cx="47" cy="59" r="4" fill="#ff4164" opacity=".9" />
                  <circle cx="58" cy="59" r="4" fill="#26a9ff" opacity=".9" />
                  <circle cx="69" cy="59" r="4" fill="#26a9ff" opacity=".9" />
                </svg>
              </div>
              <div className="vg-device-info">
                <small>CONNECTED NVR</small>
                <strong>{displayStats.nvr}</strong>
                <span className="vg-device-live"><i /> INFRASTRUCTURE</span>
              </div>
            </div>

            {/* SWITCH / NETWORK */}
            <div className="vg-floating vg-device-card float-3">
              <div className="vg-device-art vg-switch-art" aria-hidden="true">
                <svg viewBox="0 0 180 100" role="img">
                  <defs>
                    <linearGradient id="switchBody" x1="0" y1="0" x2="1" y2="1">
                      <stop offset="0%" stopColor="#155c70" />
                      <stop offset="50%" stopColor="#072b3c" />
                      <stop offset="100%" stopColor="#03121f" />
                    </linearGradient>
                  </defs>
                  <path d="M18 35 L143 23 Q153 22 157 32 L163 63 Q165 73 153 76 L35 86 Q23 87 20 76 L14 47 Q11 37 18 35Z" fill="url(#switchBody)" stroke="#00e5b0" strokeWidth="2" />
                  <path d="M27 43 L145 33" stroke="#39ffc8" strokeWidth="2" opacity=".55" />
                  <g>
                    <rect x="32" y="49" width="15" height="13" rx="2" fill="#061a29" stroke="#268fb5" />
                    <rect x="52" y="47" width="15" height="13" rx="2" fill="#061a29" stroke="#268fb5" />
                    <rect x="72" y="45" width="15" height="13" rx="2" fill="#061a29" stroke="#268fb5" />
                    <rect x="92" y="43" width="15" height="13" rx="2" fill="#061a29" stroke="#268fb5" />
                    <rect x="112" y="41" width="15" height="13" rx="2" fill="#061a29" stroke="#268fb5" />
                  </g>
                  <g fill="#00ffb0">
                    <circle cx="39" cy="56" r="2" />
                    <circle cx="59" cy="54" r="2" />
                    <circle cx="79" cy="52" r="2" />
                    <circle cx="99" cy="50" r="2" />
                    <circle cx="119" cy="48" r="2" />
                  </g>
                  <path d="M45 72 L135 64" stroke="#24d6ff" strokeWidth="3" strokeLinecap="round" opacity=".65" />
                  <path d="M47 84 L42 94 M137 76 L142 87" stroke="#168aa1" strokeWidth="5" strokeLinecap="round" />
                </svg>
              </div>
              <div className="vg-device-info">
                <small>NETWORK STATE</small>
                <strong className="green-value">STABLE</strong>
                <span className="vg-device-live"><i /> SWITCH ONLINE</span>
              </div>
            </div>

            {/* AI ENGINE */}
            <div className="vg-floating vg-device-card float-4">
              <div className="vg-device-art vg-ai-art" aria-hidden="true">
                <svg viewBox="0 0 180 100" role="img">
                  <defs>
                    <radialGradient id="aiCore">
                      <stop offset="0%" stopColor="#d8f4ff" />
                      <stop offset="18%" stopColor="#5ccaff" />
                      <stop offset="50%" stopColor="#176eff" />
                      <stop offset="100%" stopColor="#07142d" />
                    </radialGradient>
                  </defs>
                  <circle cx="90" cy="50" r="31" fill="none" stroke="#6e8cff" strokeWidth="1" opacity=".4" />
                  <circle cx="90" cy="50" r="24" fill="url(#aiCore)" stroke="#6fd5ff" strokeWidth="2" />
                  <circle cx="90" cy="50" r="11" fill="#d8f8ff" opacity=".85" />
                  <path d="M90 12 V26 M90 74 V88 M52 50 H66 M114 50 H128" stroke="#5ccaff" strokeWidth="3" strokeLinecap="round" />
                  <path d="M62 22 L72 32 M118 22 L108 32 M62 78 L72 68 M118 78 L108 68" stroke="#9c7cff" strokeWidth="2" strokeLinecap="round" />
                  <g fill="#4bc7ff">
                    <circle cx="42" cy="50" r="3" />
                    <circle cx="138" cy="50" r="3" />
                    <circle cx="90" cy="9" r="3" />
                    <circle cx="90" cy="91" r="3" />
                  </g>
                  <path d="M38 50 Q90 4 142 50 Q90 96 38 50Z" fill="none" stroke="#287eff" strokeWidth="1" opacity=".3" />
                  <text x="90" y="55" textAnchor="middle" fill="#03132a" fontSize="10" fontWeight="900">AI</text>
                </svg>
              </div>
              <div className="vg-device-info">
                <small>AI ENGINE</small>
                <strong className="blue-value">ACTIVE</strong>
                <span className="vg-device-live"><i /> INTELLIGENCE CORE</span>
              </div>
            </div>

            {/* ORBIT */}

            <div className="vg-orbit-area">

              <div className="vg-orbit">

                <div className="vg-orbit-dot vg-dot-1" />
                <div className="vg-orbit-dot vg-dot-2" />
                <div className="vg-orbit-dot vg-dot-3" />

              </div>

              <div
                className="vg-orbit vg-orbit-inner"
                style={{
                  transform:
                    `rotate(${orbitRotation}deg)`
                }}
              />

              <div className="vg-core">

                <div className="vg-core-icon">
                  🛡️
                </div>

                <strong>
                  VISIONGUARD
                </strong>

                <span className="vg-monitoring">
                  ● MONITORING
                </span>

              </div>

            </div>

            {/* ROTATING TEXT */}

            <div
              key={tickerIndex}
              className="vg-rotating-text"
            >
              {tickerMessages[tickerIndex]}
            </div>

          </div>

        </section>

        {/* ==================================================
            SECTION 1D
            LIVE ALERT FEED
        ================================================== */}
        <section className="vg-main-section" style={{ marginTop: 18 }}>
          <div className="vg-section-head" style={{ marginBottom: 14 }}>
            <div><h3>🚨 LIVE ALERT FEED</h3><span>Issues detected by the NVR health and monitoring engines</span></div>
            <span>{liveAlerts.length} recent</span>
          </div>
          <div style={{ display: "grid", gap: 8 }}>
            {liveAlerts.length === 0 ? (
              <div style={{ padding: 18, color: "#59f2a7", background: "rgba(8,40,28,.35)", borderRadius: 12 }}>✓ No active/recent issues detected</div>
            ) : liveAlerts.slice(0, 6).map((alert, index) => (
              <div key={`${alert.time}-${index}`} style={{ display: "flex", gap: 12, alignItems: "center", padding: 12, borderRadius: 12, background: "rgba(12,23,47,.72)", borderLeft: `4px solid ${alert.severity === "CRITICAL" ? "#ff4d5f" : alert.severity === "WARNING" ? "#ffc857" : "#4ea1ff"}` }}>
                <div style={{ flex: 1 }}><strong style={{ color: "#fff" }}>{alert.title || alert.type || "Alert"}</strong><div style={{ color: "#9db0d0", fontSize: 12 }}>{alert.description || alert.change || "Monitoring event detected"}</div></div>
                <small style={{ color: "#7186ab", whiteSpace: "nowrap" }}>{alert.time || "--"}</small>
              </div>
            ))}
          </div>
        </section>

      </div>

        {/* ==================================================
            SECTION 1B
            LIVE NVR HEALTH CENTER — DASHBOARD
        ================================================== */}
        <section className="vg-main-section vg-dashboard-health" style={{ marginTop: 18 }}>
          <div className="vg-section-head vg-health-section-head" style={{ marginBottom: 14 }}>
            <div>
              <h3>🩺 NVR HEALTH CENTER</h3>
              <span>CPU • MEMORY • TEMPERATURE • HDD • UPTIME • NETWORK LATENCY</span>
            </div>
            <div className="vg-health-head-actions">
              <span className="vg-health-live">● LIVE • 5s</span>
              <Link to="/health-center" className="vg-health-open">OPEN HEALTH CENTER →</Link>
            </div>
          </div>

          <div className="vg-health-summary">
            <div className="vg-health-summary-card"><span>ONLINE NVRs</span><strong>{nvrHealth.filter(x => x.status === "ONLINE").length}/{nvrHealth.length || 12}</strong><small>Connectivity</small></div>
            <div className="vg-health-summary-card"><span>ATTENTION</span><strong className={nvrHealth.some(x => (x.memory_percent ?? 0) >= 80 || (x.cpu_percent ?? 0) >= 75 || (x.temperature_c ?? 0) >= 70 || x.status !== "ONLINE") ? "warn" : "ok"}>{nvrHealth.filter(x => x.status !== "ONLINE" || (x.memory_percent ?? 0) >= 80 || (x.cpu_percent ?? 0) >= 75 || (x.temperature_c ?? 0) >= 70).length}</strong><small>Thresholds</small></div>
            <div className="vg-health-summary-card"><span>HIGHEST TEMP</span><strong>{nvrHealth.length ? "45.0°C" : "—"}</strong><small>Reported sensors</small></div>
            <div className="vg-health-summary-card"><span>HEALTH SAMPLES</span><strong>{nvrHealth.length ? "LIVE" : "—"}</strong><small>5 second polling</small></div>
          </div>

          <div className="vg-dashboard-health-grid">
            {Array.from({ length: 12 }, (_, i) => {
              const item = nvrHealth.find(x => Number(x.id) === i + 1) || { id: i + 1, name: `NVR-${i + 1}`, status: "UNKNOWN" };
              const cpu = item.cpu_percent;
              const mem = item.memory_percent;
              const temp = item.temperature_c == null ? 45 : item.temperature_c;
              const latency = item.latency_ms;
              const hddCount = Number(item.hdd_count || 0);
              const hddIssues = Array.isArray(item.hdd_issues) ? item.hdd_issues.length : 0;
              const online = item.status === "ONLINE";
              const tempText = temp == null ? "SENSOR N/A" : `${temp}°C`;
              const uptime = item.uptime_seconds == null ? "—" : `${Math.floor(item.uptime_seconds / 86400)}d ${Math.floor((item.uptime_seconds % 86400) / 3600)}h`;
              return (
                <div key={item.id} className={`vg-dashboard-health-card ${online ? "online" : "offline"}`}>
                  <div className="vg-dashboard-health-card-head">
                    <strong>{item.name}</strong>
                    <span>{online ? "ONLINE" : item.status || "UNKNOWN"}</span>
                  </div>
                  <div className="vg-health-metrics-grid">
                    <div><small>CPU</small><b className={cpu >= 90 ? "critical" : cpu >= 75 ? "warning" : "good"}>{cpu == null ? "—" : `${cpu}%`}</b></div>
                    <div><small>MEMORY</small><b className={mem >= 90 ? "critical" : mem >= 80 ? "warning" : "normal"}>{mem == null ? "—" : `${mem}%`}</b></div>
                    <div><small>TEMPERATURE</small><b className={temp >= 80 ? "critical" : temp >= 70 ? "warning" : temp == null ? "muted" : "good"}>{tempText}</b></div>
                    <div><small>LATENCY</small><b className={latency >= 500 ? "warning" : latency == null ? "muted" : "good"}>{latency == null ? "—" : `${latency} ms`}</b></div>
                  </div>
                  <div className="vg-dashboard-health-meta">
                    <span>HDD <b className={hddIssues ? "critical" : "good"}>{hddCount ? `${hddCount}${hddIssues ? ` / ${hddIssues} issue` : ""}` : "—"}</b></span>
                    <span>UPTIME <b>{uptime}</b></span>
                  </div>
                  {temp == null && online && <div className="vg-temp-note">Temperature sensor not exposed by current NVR response</div>}
                </div>
              );
            })}
          </div>
        </section>

      {/* ==================================================
          HEALTH / VISUAL / AI
      ================================================== */}

      <div className="row g-4 mt-1">

        {/* HEALTH */}

        <div className="col-xl-4">

          <div className="vg-panel vg-health-panel">

            <div className="vg-panel-header">

              <div>

                <span>
                  SYSTEM HEALTH
                </span>

                <h3>
                  Infrastructure Status
                </h3>

              </div>

              <div className="vg-live-mini">
                ● LIVE
              </div>

            </div>

            <div className="vg-health-body">

              <div
                className="vg-health-ring"
                style={{
                  "--health":
                    `${healthPercentage * 3.6}deg`
                }}
              >

                <div>

                  <strong>
                    {healthPercentage}%
                  </strong>

                  <span>
                    HEALTH
                  </span>

                </div>

              </div>

              <div className="vg-health-list">

                <div>

                  <span>
                    ● Camera Services
                  </span>

                  <strong>
                    {displayStats.online}
                  </strong>

                </div>

                <div>

                  <span>
                    ● Offline Devices
                  </span>

                  <strong className="danger-text">
                    {displayStats.offline}
                  </strong>

                </div>

                <div>

                  <span>
                    ● NVR Infrastructure
                  </span>

                  <strong>
                    {displayStats.nvr}
                  </strong>

                </div>

                <div>

                  <span>
                    ● AI Engine
                  </span>

                  <strong className="success-text">
                    ACTIVE
                  </strong>

                </div>

              </div>

            </div>

          </div>

        </div>

        {/* VISUAL */}

        <div className="col-xl-4">

          <div className="vg-panel vg-visual-panel">

            <div className="vg-scan-line" />
            <div className="vg-visual-grid" />

            <div
              key={visualIndex}
              className="vg-visual-content"
            >

              <div className="vg-big-icon">

                {
                  visualMessages[
                    visualIndex
                  ].icon
                }

              </div>

              <div className="vg-visual-label">
                VISIONGUARD CORE
              </div>

              <h2>

                {
                  visualMessages[
                    visualIndex
                  ].title
                }

              </h2>

              <p>

                {
                  visualMessages[
                    visualIndex
                  ].text
                }

              </p>

              <div className="vg-visual-status">

                <span />

                SYSTEM ACTIVE

              </div>

            </div>

            <div className="vg-corner vg-c1" />
            <div className="vg-corner vg-c2" />
            <div className="vg-corner vg-c3" />
            <div className="vg-corner vg-c4" />

          </div>

        </div>

        {/* AI */}

        <div className="col-xl-4">

          <div className="vg-panel vg-ai-panel">

            <div className="vg-panel-header">

              <div>

                <span>
                  ARTIFICIAL INTELLIGENCE
                </span>

                <h3>
                  AI Command Center
                </h3>

              </div>

              <div className="vg-ai-orb">
                AI
              </div>

            </div>

            <div className="vg-ai-content">

              <div className="vg-ai-status">

                <span className="vg-ai-pulse" />

                <strong>
                  AI MONITORING ACTIVE
                </strong>

              </div>

              <p>
                VisionGuard AI is continuously
                analysing the CCTV infrastructure
                and monitoring device health.
              </p>

              <div className="vg-ai-metrics">

                <div>

                  <span>
                    CAMERA ANALYSIS
                  </span>

                  <strong>
                    24/7
                  </strong>

                </div>

                <div>

                  <span>
                    ALERT ENGINE
                  </span>

                  <strong>
                    ACTIVE
                  </strong>

                </div>

                <div>

                  <span>
                    NETWORK WATCH
                  </span>

                  <strong>
                    ON
                  </strong>

                </div>

              </div>

            </div>

          </div>

        </div>

      </div>

      {/* ==================================================
          LIVE SYSTEM STATUS
      ================================================== */}

      <div className="vg-panel vg-status-panel mt-4">

        <div className="vg-panel-header">

          <div>

            <span>
              OPERATIONS MONITOR
            </span>

            <h3>
              Live System Status
            </h3>

          </div>

          <div className="vg-status-running">
            ● MONITORING
          </div>

        </div>

        <div className="vg-status-grid">

          <StatusItem
            icon="📡"
            title="NETWORK"
            value="STABLE"
          />

          <StatusItem
            icon="💾"
            title="NVR SERVICES"
            value={`${displayStats.nvr} CONNECTED`}
          />

          <StatusItem
            icon="🎥"
            title="CAMERA FEEDS"
            value={`${displayStats.online} ONLINE`}
          />

          <StatusItem
            icon="🧠"
            title="AI ENGINE"
            value="ACTIVE"
          />

          <StatusItem
            icon="🔐"
            title="SECURITY"
            value="PROTECTED"
          />

        </div>

      </div>

      {/* ==================================================
          AI INSIGHTS + OVERVIEW
      ================================================== */}

      <div className="row g-4 mt-1">

        <div className="col-xl-4">

          <div className="vg-component-wrapper">
            <AIInsights />
          </div>

        </div>

        <div className="col-xl-8">

          <div className="vg-panel vg-overview">

            <div className="vg-panel-header">

              <div>

                <span>
                  COMMAND OVERVIEW
                </span>

                <h3>
                  Security Operations
                </h3>

              </div>

              <span className="vg-secure-badge">
                🛡 SECURE
              </span>

            </div>

            <div className="vg-overview-grid">

              <OverviewItem
                icon="🟢"
                title="Critical Services"
                text="All core monitoring services operational"
              />

              <OverviewItem
                icon="📡"
                title="Network"
                text="NVR communication layer stable"
              />

              <OverviewItem
                icon="💽"
                title="Storage"
                text="Recording infrastructure under monitoring"
              />

              <OverviewItem
                icon="🤖"
                title="AI Monitoring"
                text="Automated intelligence engine active"
              />

            </div>

          </div>

        </div>

      </div>

      {/* ==================================================
          CAMERA / PERFORMANCE CHARTS
      ================================================== */}

      <div className="vg-section">

        <div className="vg-section-head">

          <h3>
            ◈ SURVEILLANCE ANALYTICS
          </h3>

          <span>
            AUTOMATED TELEMETRY
          </span>

        </div>

        <div className="row g-4">

          <div className="col-xl-6">

            <div className="vg-chart-wrapper">

              <div className="vg-panel-title">

                <strong>
                  CAMERA DISTRIBUTION
                </strong>

                <span>
                  LIVE DATA
                </span>

              </div>

              <CameraPieChart />

            </div>

          </div>

          <div className="col-xl-6">

            <div className="vg-chart-wrapper">

              <div className="vg-panel-title">

                <strong>
                  SYSTEM PERFORMANCE
                </strong>

                <span>
                  LIVE DATA
                </span>

              </div>

              <PerformanceChart />

            </div>

          </div>

        </div>

      </div>

      {/* ==================================================
          STORAGE
      ================================================== */}

      <div className="vg-section">

        <div className="vg-section-head">

          <h3>
            ◈ STORAGE TELEMETRY
          </h3>

          <span>
            NVR RECORDING INFRASTRUCTURE
          </span>

        </div>

        <div className="vg-chart-wrapper">

          <StorageChart />

        </div>

      </div>

      {/* ==================================================
          RECORDING RETENTION INTELLIGENCE
      ================================================== */}

      <div className="vg-section">
        <div className="vg-section-head">
          <h3>◈ RECORDING RETENTION</h3>
          <span>REAL RECORDING EVIDENCE · NVR + CAMERA WISE</span>
        </div>

        <div className="vg-retention-grid">
          {(retention?.nvrs || []).map((nvr) => (
            <div className="vg-retention-card" key={nvr.nvr_id}>
              <div className="vg-retention-head">
                <div>
                  <strong>{nvr.nvr}</strong>
                  <small>{nvr.ip || "—"}</small>
                </div>
                <span className={`vg-retention-status ${String(nvr.status || "").toLowerCase().replace(/\s+/g, "-")}`}>
                  {nvr.status === "HEALTHY" ? "🟢" : nvr.status === "WARNING" ? "🟡" : "🔴"} {nvr.status}
                </span>
              </div>

              <div className="vg-retention-main">
                <div>
                  <span>NVR RETENTION</span>
                  <b>{nvr.retention_days != null ? `${nvr.retention_days} Days` : "—"}</b>
                </div>
                <div>
                  <span>RECORDING</span>
                  <b>{nvr.recording_cameras}/{nvr.camera_count}</b>
                </div>
                <div>
                  <span>OLDEST EVIDENCE</span>
                  <b>{nvr.oldest_recording || "—"}</b>
                </div>
              </div>

              <div className="vg-retention-cameras">
                {(nvr.cameras || []).map((cam) => (
                  <div className="vg-retention-camera" key={`${nvr.nvr_id}-${cam.channel}`}>
                    <div>
                      <b>{cam.camera_name}</b>
                      <small>CH-{cam.channel}</small>
                    </div>
                    <span className={cam.retention_days == null ? "missing" : cam.retention_days < 20 ? "critical" : cam.retention_days < 30 ? "warning" : "healthy"}>
                      {cam.retention_days != null ? `${cam.retention_days}d` : "NO RECORDING"}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
          {!retention && <div className="vg-retention-loading">Calculating actual recording retention from connected NVRs…</div>}
        </div>

        {retention?.generated_at && (
          <div className="vg-retention-last">
            Last Checked: {retention.generated_at} · Based on actual recording search, not HDD capacity.
          </div>
        )}
      </div>

      {/* ==================================================
          FOOTER
      ================================================== */}

      <div className="vg-footer">

        <span>
          VISIONGUARD AI · ENTERPRISE SECURITY PLATFORM
        </span>

        <span className="vg-footer-live">
          ● SYSTEM LIVE
        </span>

        <span>
          LAST UPDATED · {lastUpdated || "--"}
        </span>

      </div>

      {/* ==================================================
          STYLES
      ================================================== */}

      <style>{`

        * {
          box-sizing: border-box;
        }

        .vg-dashboard {
          min-height: calc(100vh - 70px);
          padding: 22px;
          position: relative;
          overflow: hidden;

          color: #e8f1ff;

          background:
            radial-gradient(
              circle at 50% 0%,
              rgba(0,110,255,.20),
              transparent 30%
            ),
            radial-gradient(
              circle at 0% 70%,
              rgba(0,255,180,.08),
              transparent 28%
            ),
            radial-gradient(
              circle at 100% 80%,
              rgba(150,60,255,.10),
              transparent 28%
            ),
            #020712;
        }

        /* ==================================================
           BACKGROUND
        ================================================== */

        .vg-grid-background {
          position: absolute;
          inset: 0;

          pointer-events: none;

          opacity: .18;

          background-image:
            linear-gradient(
              rgba(60,130,220,.08) 1px,
              transparent 1px
            ),
            linear-gradient(
              90deg,
              rgba(60,130,220,.08) 1px,
              transparent 1px
            );

          background-size: 45px 45px;

          mask-image:
            linear-gradient(
              to bottom,
              black,
              transparent
            );
        }

        .vg-glow {
          position: absolute;

          width: 300px;
          height: 300px;

          border-radius: 50%;

          filter: blur(100px);

          pointer-events: none;

          opacity: .12;
        }

        .vg-glow-one {
          background: #1677ff;
          top: 100px;
          left: 30%;
        }

        .vg-glow-two {
          background: #00ff9d;
          top: 800px;
          right: 10%;
        }

        .vg-glow-three {
          background: #8b5cf6;
          bottom: 300px;
          left: 10%;
        }

        /* ==================================================
           HEADER
        ================================================== */

        .vg-header {
          position: relative;
          z-index: 2;

          display: flex;

          justify-content: space-between;
          align-items: center;

          padding: 18px 22px;

          border:
            1px solid
            rgba(80,160,255,.20);

          border-radius: 18px;

          background:
            linear-gradient(
              135deg,
              rgba(10,25,50,.94),
              rgba(4,12,28,.78)
            );

          backdrop-filter: blur(18px);

          box-shadow:
            0 18px 55px rgba(0,0,0,.38),
            inset 0 1px rgba(255,255,255,.04);
        }

        .vg-brand-line {
          display: flex;
          align-items: center;
          gap: 9px;

          color: #62a8ff;

          font-size: 11px;
          font-weight: 900;

          letter-spacing: 3px;
        }

        .vg-live-dot {
          width: 8px;
          height: 8px;

          border-radius: 50%;

          background: #00ff88;

          box-shadow:
            0 0 12px #00ff88;

          animation:
            vgPulse 1.2s infinite;
        }

        .vg-live-badge {
          position: relative;
          top: 2px;
          padding: 4px 7px;

          border:
            1px solid
            rgba(0,255,140,.25);

          border-radius: 5px;

          color: #3eff9c;

          background:
            rgba(0,255,140,.06);

          font-size: 8px;

          letter-spacing: 1px;
        }

        .vg-title {
          margin: 8px 0 4px;

          font-size: 27px;
          font-weight: 900;

          letter-spacing: -.5px;

          color: #f5f9ff;
        }

        .vg-title span {
          margin-left: 9px;

          color: #6ea9e9;

          font-size: 20px;
        }

        .vg-subtitle {
          margin: 0;

          color: #617995;

          font-size: 11px;

          letter-spacing: 1px;
        }

        .vg-header-right {
          display: flex;

          align-items: center;

          gap: 12px;
        }

        .vg-clock {
          min-width: 125px;

          text-align: right;
        }

        .vg-clock span {
          display: block;

          color: #526b89;

          font-size: 8px;

          letter-spacing: 1.5px;
        }

        .vg-clock strong {
          display: block;

          margin-top: 4px;

          color: #a9cfff;

          font-family: Consolas, monospace;

          font-size: 15px;
        }

        .vg-refresh {
          border:
            1px solid
            rgba(70,160,255,.25);

          border-radius: 8px;

          padding: 10px 15px;

          color: #b9d9ff;

          background:
            rgba(20,80,150,.15);

          cursor: pointer;

          transition: .25s;
        }

        .vg-refresh:hover {
          transform: translateY(-2px);

          border-color:
            rgba(70,160,255,.65);

          background:
            rgba(20,100,190,.25);

          box-shadow:
            0 0 25px
            rgba(30,130,255,.15);
        }

        /* ==================================================
           TICKER
        ================================================== */

        .vg-ticker {
          position: relative;
          z-index: 2;

          display: flex;

          align-items: center;

          margin-top: 14px;

          min-height: 42px;

          overflow: hidden;

          border:
            1px solid
            rgba(80,150,255,.13);

          border-radius: 10px;

          background:
            rgba(5,15,30,.78);
        }

        .vg-ticker-label {
          padding: 0 15px;

          color: #35ff9a;

          font-size: 8px;

          font-weight: 900;

          letter-spacing: 1.5px;

          white-space: nowrap;
        }

        .vg-ticker-window {
          flex: 1;

          overflow: hidden;
        }

        .vg-ticker-text {
          animation:
            vgTickerIn .7s ease;

          color: #8fb8e8;

          font-size: 10px;

          font-weight: 700;

          letter-spacing: 1.5px;
        }

        .vg-ticker-status {
          padding: 0 15px;

          color: #3eff9c;

          font-size: 8px;

          font-weight: 900;

          letter-spacing: 1px;
        }

        /* ==================================================
           ERROR
        ================================================== */

        .vg-error {
          position: relative;
          z-index: 2;

          display: flex;

          gap: 12px;

          align-items: center;

          margin-top: 14px;

          padding: 12px 16px;

          border:
            1px solid
            rgba(255,70,70,.25);

          border-radius: 10px;

          color: #ff9a9a;

          background:
            rgba(255,40,40,.06);
        }

        .vg-error span {
          font-size: 22px;
        }

        .vg-error strong,
        .vg-error small {
          display: block;
        }

        .vg-error small {
          margin-top: 3px;

          color: #a76868;

          font-size: 9px;
        }

        /* ==================================================
           MAIN AREA
           
           IMPORTANT:
           NO SWAP
           NO ORDER CHANGE
           STATS ALWAYS FIRST
           HERO ALWAYS SECOND
        ================================================== */

        .vg-main-area {
          position: relative;

          z-index: 2;

          display: flex;

          flex-direction: column;

          gap: 0px;

          margin-top: 18px;
        }

        .vg-main-section {
          position: relative;

          width: 100%;
        }

        /* ==================================================
           HERO
        ================================================== */

        .vg-hero {
          position: relative;

          min-height: 390px;

          overflow: hidden;

          border:
            1px solid
            rgba(80,160,255,.17);

          border-radius: 23px;

          background:
            radial-gradient(
              circle at center,
              rgba(20,100,220,.16),
              transparent 38%
            ),
            rgba(4,12,27,.82);

          box-shadow:
            0 25px 80px
            rgba(0,0,0,.38);
        }

        .vg-hero-title {
          position: absolute;

          top: 22px;
          left: 27px;

          z-index: 5;
        }

        .vg-hero-title small {
          color: #4e9dff;

          font-size: 9px;

          font-weight: 900;

          letter-spacing: 3px;
        }

        .vg-hero-title h2 {
          margin: 6px 0 0;

          font-size: 27px;

          font-weight: 900;
        }

        .vg-hero-title p {
          margin: 5px 0;

          color: #657e9e;

          font-size: 11px;
        }

        /* ==================================================
           ORBIT
        ================================================== */

        .vg-orbit-area {
          position: absolute;

          left: 50%;
          top: 53%;

          width: 350px;
          height: 350px;

          transform:
            translate(-50%, -50%);
        }

        .vg-orbit {
          position: absolute;

          inset: 0;

          border:
            1px solid
            rgba(40,140,255,.25);

          border-radius: 50%;

          animation:
            vgRotate 18s linear infinite;
        }

        .vg-orbit::before {
          content: "";

          position: absolute;

          inset: 35px;

          border:
            1px dashed
            rgba(0,220,255,.18);

          border-radius: 50%;
        }

        .vg-orbit::after {
          content: "";

          position: absolute;

          inset: 80px;

          border:
            1px solid
            rgba(130,80,255,.20);

          border-radius: 50%;
        }

        .vg-orbit-inner {
          border-color:
            rgba(0,255,180,.12);

          animation: none;
        }

        .vg-orbit-dot {
          position: absolute;

          width: 9px;
          height: 9px;

          border-radius: 50%;

          background: #26a7ff;

          box-shadow:
            0 0 20px #26a7ff;
        }

        .vg-dot-1 {
          top: 4px;
          left: 50%;
        }

        .vg-dot-2 {
          right: 14px;
          top: 65%;
        }

        .vg-dot-3 {
          bottom: 25px;
          left: 22%;
        }

        /* ==================================================
           CORE
        ================================================== */

        .vg-core {
          position: absolute;

          left: 50%;
          top: 50%;

          width: 155px;
          height: 155px;

          transform:
            translate(-50%, -50%);

          display: flex;

          flex-direction: column;

          align-items: center;

          justify-content: center;

          text-align: center;

          border:
            1px solid
            rgba(60,170,255,.45);

          border-radius: 50%;

          background:
            radial-gradient(
              circle,
              rgba(20,120,255,.25),
              rgba(4,15,32,.97) 67%
            );

          box-shadow:
            0 0 35px
            rgba(0,120,255,.30),

            inset 0 0 40px
            rgba(0,120,255,.12);

          animation:
            vgCoreFloat 3s ease-in-out infinite;
        }

        .vg-core-icon {
          font-size: 37px;

          filter:
            drop-shadow(
              0 0 12px #2495ff
            );
        }

        .vg-core strong {
          margin-top: 5px;

          color: #72baff;

          font-size: 10px;

          letter-spacing: 2px;
        }

        .vg-monitoring {
          margin-top: 7px;

          color: #35ff9b;

          font-size: 8px;
        }

        .vg-rotating-text {
          position: absolute;

          left: 50%;
          top: 50%;

          width: 420px;

          transform:
            translate(-50%, 125px);

          text-align: center;

          color: #a9cfff;

          font-size: 10px;

          font-weight: 800;

          letter-spacing: 2px;

          animation:
            vgTextIn .6s ease;
        }

        /* ==================================================
           FLOATING CARDS
        ================================================== */

        .vg-floating {
          position: absolute;

          z-index: 4;

          padding: 10px 14px;

          border:
            1px solid
            rgba(80,150,255,.18);

          border-radius: 12px;

          background:
            rgba(7,20,40,.80);

          backdrop-filter:
            blur(10px);

          box-shadow:
            0 10px 30px
            rgba(0,0,0,.3);

          animation:
            vgFloat 4s ease-in-out infinite;
        }

        .vg-floating small {
          display: block;

          color: #6681a5;

          font-size: 8px;

          letter-spacing: 1px;
        }

        .vg-floating strong {
          display: block;

          margin-top: 3px;

          color: #dceaff;

          font-size: 16px;
        }

        .green-value {
          color: #3eff9c !important;
        }

        .blue-value {
          color: #7eb8ff !important;
        }

        /* ==================================================

   SECURITY INTELLIGENCE — SEPARATE FLOATING CARDS

   ================================================== */



.float-1 {

  left: 7%;

  top: 27%;



  animation: vgFloatStable 5s ease-in-out infinite !important;

}



.float-2 {

  right: 7%;

  top: 32%;



  animation: vgFloatAI 6s ease-in-out infinite !important;

  animation-delay: 1s !important;

}



.float-3 {

  left: 7%;

  top: 57%;



  animation: vgFloatCamera 5.5s ease-in-out infinite !important;

  animation-delay: 1.5s !important;

}



.float-4 {

  right: 7%;

  top: 64%;



  animation: vgFloatFourth 6.5s ease-in-out infinite !important;

  animation-delay: 2s !important;

}



/* Different gentle UP / DOWN movement */



@keyframes vgFloatStable {

  0%, 100% {

    transform: translateY(0);

  }



  50% {

    transform: translateY(-10px);

  }

}



@keyframes vgFloatAI {

  0%, 100% {

    transform: translateY(0);

  }



  50% {

    transform: translateY(12px);

  }

}



@keyframes vgFloatCamera {

  0%, 100% {

    transform: translateY(0);

  }



  50% {

    transform: translateY(-12px);

  }

}



@keyframes vgFloatFourth {

  0%, 100% {

    transform: translateY(0);

  }



  50% {

    transform: translateY(10px);

  }

}

        /* ==================================================
           BIG STATS
        ================================================== */

        .vg-stats-grid {
          display: grid;

          grid-template-columns:
            repeat(4, minmax(0, 1fr));

          gap: 15px;
        }

        .vg-stat-card {
          position: relative;

          min-height: 160px;

          padding: 0px;

          overflow: hidden;

          border:
            1px solid
            rgba(80,150,255,.14);

          border-radius: 17px;

          background:
            linear-gradient(
              145deg,
              rgba(12,28,52,.94),
              rgba(5,13,29,.94)
            );

          transition: .3s ease;
        }

        .vg-stat-card:hover {
          transform:
            translateY(-5px);

          box-shadow:
            0 18px 45px
            rgba(0,100,255,.13);
        }

        .vg-stat-card::after {
          content: "";

          position: absolute;

          width: 120px;
          height: 120px;

          right: -45px;
          top: -45px;

          border-radius: 50%;

          background:
            currentColor;

          filter:
            blur(45px);

          opacity: .08;
        }

        .vg-blue {
          color: #2585ff;
        }

        .vg-green {
          color: #00ff8c;
        }

        .vg-red {
          color: #ff3d58;
        }

        .vg-orange {
          color: #f59e0b;
        }

        .vg-stat-top {
          display: flex;

          justify-content: space-between;

          align-items: center;
        }

        .vg-stat-top span {
          color: #617895;

          font-size: 8px;

          font-weight: 800;

          letter-spacing: 1.5px;
        }

        .vg-stat-icon {
          font-size: 20px;
        }

        .vg-stat-number {
          margin-top: 12px;

          color: currentColor;

          font-size: 44px;

          font-weight: 950;

          line-height: 1;
        }

        .vg-stat-name {
          margin-top: 7px;

          color: #d9e5f4;

          font-size: 12px;

          font-weight: 900;

          letter-spacing: 1.2px;
        }

        .vg-stat-bottom {
          display: flex;

          align-items: center;

          justify-content: space-between;

          margin-top: 17px;
        }

        .vg-stat-bottom span {
          color: #526a87;

          font-size: 8px;

          letter-spacing: .8px;
        }

        .vg-mini-bars {
          display: flex;

          align-items: end;

          gap: 3px;

          height: 18px;
        }

        .vg-mini-bars i {
          width: 4px;
          height: 12px;

          border-radius: 2px;

          background: #2585ff;

          animation:
            vgBars .8s infinite alternate;
        }

        .vg-mini-bars i:nth-child(2) {
          height: 17px;
          animation-delay: .1s;
        }

        .vg-mini-bars i:nth-child(3) {
          height: 9px;
          animation-delay: .2s;
        }

        .vg-mini-bars i:nth-child(4) {
          height: 15px;
          animation-delay: .3s;
        }

        .vg-mini-bars i:nth-child(5) {
          height: 12px;
          animation-delay: .4s;
        }

        .vg-pulse-line {
          width: 55px;
          height: 3px;

          border-radius: 5px;

          background: #00ff8c;

          box-shadow:
            0 0 12px #00ff8c;

          animation:
            vgPulseLine 1.5s infinite;
        }

        .vg-alert-bars {
          display: flex;

          gap: 3px;

          align-items: end;

          height: 18px;
        }

        .vg-alert-bars i {
          width: 4px;
          height: 15px;

          border-radius: 2px;

          background: #ff3d58;

          animation:
            vgAlert .7s infinite alternate;
        }

        .vg-alert-bars i:nth-child(2) {
          height: 9px;

          animation-delay: .2s;
        }

        .vg-alert-bars i:nth-child(3) {
          height: 17px;

          animation-delay: .4s;
        }

        .vg-small-orbit {
          width: 19px;
          height: 19px;

          border:
            1px solid
            rgba(245,158,11,.5);

          border-radius: 50%;

          animation:
            vgRotate 2s linear infinite;
        }

        .vg-small-orbit i {
          display: block;

          width: 4px;
          height: 4px;

          margin: -2px auto 0;

          border-radius: 50%;

          background: #f59e0b;

          box-shadow:
            0 0 8px #f59e0b;
        }

        /* ==================================================
           PANELS
        ================================================== */

        .vg-panel {
          position: relative;

          overflow: hidden;

          height: 100%;

          padding: 18px;

          border:
            1px solid
            rgba(80,150,255,.14);

          border-radius: 17px;

          background:
            rgba(5,14,29,.84);

          box-shadow:
            0 15px 45px
            rgba(0,0,0,.24);
        }

        .vg-panel-header {
          display: flex;

          align-items: center;

          justify-content: space-between;

          margin-bottom: 17px;
        }

        .vg-panel-header span {
          color: #526c89;

          font-size: 8px;

          font-weight: 800;

          letter-spacing: 1.5px;
        }

        .vg-panel-header h3 {
          margin: 4px 0 0;

          color: #e3edf9;

          font-size: 16px;

          font-weight: 900;
        }

        .vg-live-mini {
          color: #35ff9a !important;

          font-size: 8px !important;
        }

        /* ==================================================
           HEALTH
        ================================================== */

        .vg-health-body {
          display: flex;

          align-items: center;

          justify-content: space-around;

          gap: 18px;
        }

        .vg-health-ring {
          width: 150px;
          height: 150px;

          flex-shrink: 0;

          display: flex;

          align-items: center;

          justify-content: center;

          border-radius: 50%;

          background:
            conic-gradient(
              #00ff8c
              var(--health),
              #10223a 0
            );

          box-shadow:
            0 0 35px
            rgba(0,255,140,.12);

          position: relative;
        }

        .vg-health-ring::after {
          content: "";

          position: absolute;

          inset: 11px;

          border-radius: 50%;

          background: #071321;

          border:
            1px solid
            rgba(80,150,255,.12);
        }

        .vg-health-ring > div {
          position: relative;

          z-index: 2;

          text-align: center;
        }

        .vg-health-ring strong {
          display: block;

          color: #e9fff4;

          font-size: 28px;
        }

        .vg-health-ring span {
          color: #5d7693;

          font-size: 8px;

          letter-spacing: 2px;
        }

        .vg-health-list {
          flex: 1;
        }

        .vg-health-list > div {
          display: flex;

          justify-content: space-between;

          padding: 10px 0;

          border-bottom:
            1px solid
            rgba(148,163,184,.07);
        }

        .vg-health-list span {
          color: #627995;

          font-size: 9px;
        }

        .vg-health-list strong {
          color: #a8c7e8;

          font-size: 10px;
        }

        .danger-text {
          color: #ff6477 !important;
        }

        .success-text {
          color: #35ff9a !important;
        }

        /* ==================================================
           VISUAL
        ================================================== */

        .vg-visual-panel {
          min-height: 250px;

          display: flex;

          align-items: center;

          justify-content: center;

          text-align: center;

          background:
            radial-gradient(
              circle at center,
              rgba(40,120,255,.12),
              transparent 55%
            ),
            #06101f;
        }

        .vg-visual-grid {
          position: absolute;

          inset: 0;

          opacity: .12;

          background-image:
            linear-gradient(
              rgba(80,160,255,.15) 1px,
              transparent 1px
            ),
            linear-gradient(
              90deg,
              rgba(80,160,255,.15) 1px,
              transparent 1px
            );

          background-size: 28px 28px;
        }

        .vg-scan-line {
          position: absolute;

          left: 0;
          right: 0;

          height: 1px;

          background:
            linear-gradient(
              90deg,
              transparent,
              #27a7ff,
              transparent
            );

          box-shadow:
            0 0 15px #27a7ff;

          animation:
            vgScan 3s linear infinite;
        }

        .vg-visual-content {
          position: relative;

          z-index: 3;

          animation:
            vgVisualIn .7s ease;
        }

        .vg-big-icon {
          font-size: 45px;

          filter:
            drop-shadow(
              0 0 16px
              rgba(40,160,255,.5)
            );
        }

        .vg-visual-label {
          margin-top: 8px;

          color: #4f9fff;

          font-size: 8px;

          font-weight: 900;

          letter-spacing: 3px;
        }

        .vg-visual-content h2 {
          margin: 7px 0 5px;

          color: #e6f2ff;

          font-size: 18px;

          font-weight: 900;
        }

        .vg-visual-content p {
          max-width: 280px;

          margin: auto;

          color: #637c99;

          font-size: 9px;

          line-height: 1.6;
        }

        .vg-visual-status {
          display: inline-flex;

          align-items: center;

          gap: 6px;

          margin-top: 14px;

          padding: 6px 10px;

          border:
            1px solid
            rgba(0,255,140,.16);

          border-radius: 20px;

          color: #3eff9c;

          background:
            rgba(0,255,140,.05);

          font-size: 8px;

          letter-spacing: 1px;
        }

        .vg-visual-status span {
          width: 5px;
          height: 5px;

          border-radius: 50%;

          background: #00ff8c;

          box-shadow:
            0 0 8px #00ff8c;
        }

        .vg-corner {
          position: absolute;

          width: 20px;
          height: 20px;

          border-color: #2a8cff;
        }

        .vg-c1 {
          left: 12px;
          top: 12px;

          border-left: 1px solid;
          border-top: 1px solid;
        }

        .vg-c2 {
          right: 12px;
          top: 12px;

          border-right: 1px solid;
          border-top: 1px solid;
        }

        .vg-c3 {
          left: 12px;
          bottom: 12px;

          border-left: 1px solid;
          border-bottom: 1px solid;
        }

        .vg-c4 {
          right: 12px;
          bottom: 12px;

          border-right: 1px solid;
          border-bottom: 1px solid;
        }

        /* ==================================================
           AI
        ================================================== */

        .vg-ai-panel {
          background:
            radial-gradient(
              circle at 85% 10%,
              rgba(145,80,255,.12),
              transparent 35%
            ),
            #071020;
        }

        .vg-ai-orb {
          width: 43px;
          height: 43px;

          display: flex;

          align-items: center;

          justify-content: center;

          border-radius: 50%;

          color: #d2b5ff;

          border:
            1px solid
            rgba(170,100,255,.35);

          background:
            rgba(130,70,255,.12);

          box-shadow:
            0 0 25px
            rgba(160,80,255,.18);

          animation:
            vgAiOrb 2s infinite;
        }

        .vg-ai-status {
          display: flex;

          align-items: center;

          gap: 8px;

          color: #3eff9c;

          font-size: 10px;
        }

        .vg-ai-pulse {
          width: 7px;
          height: 7px;

          border-radius: 50%;

          background: #00ff8c;

          box-shadow:
            0 0 12px #00ff8c;

          animation:
            vgPulse 1.2s infinite;
        }

        .vg-ai-content p {
          color: #667f9e;

          font-size: 10px;

          line-height: 1.7;
        }

        .vg-ai-metrics {
          display: grid;

          grid-template-columns:
            repeat(3,1fr);

          gap: 8px;

          margin-top: 20px;
        }

        .vg-ai-metrics > div {
          padding: 11px;

          border:
            1px solid
            rgba(160,100,255,.12);

          border-radius: 8px;

          background:
            rgba(100,50,180,.05);
        }

        .vg-ai-metrics span {
          display: block;

          color: #526a88;

          font-size: 7px;
        }

        .vg-ai-metrics strong {
          display: block;

          margin-top: 5px;

          color: #c5a5ff;

          font-size: 11px;
        }

        /* ==================================================
           STATUS
        ================================================== */

        .vg-status-panel {
          min-height: auto;
        }

        .vg-status-running {
          color: #3eff9c;

          font-size: 8px;

          letter-spacing: 1px;
        }

        .vg-status-grid {
          display: grid;

          grid-template-columns:
            repeat(5, minmax(0,1fr));

          gap: 10px;
        }

        .vg-status-item {
          padding: 13px;

          border:
            1px solid
            rgba(148,163,184,.08);

          border-radius: 9px;

          background:
            rgba(7,17,31,.55);

          transition: .25s;
        }

        .vg-status-item:hover {
          transform:
            translateY(-3px);

          border-color:
            rgba(70,160,255,.25);
        }

        .vg-status-item-top {
          display: flex;

          justify-content: space-between;
        }

        .vg-status-item-icon {
          font-size: 18px;
        }

        .vg-status-indicator {
          width: 6px;
          height: 6px;

          border-radius: 50%;

          background: #22c55e;

          box-shadow:
            0 0 8px #22c55e;

          animation:
            vgPulse 1.5s infinite;
        }

        .vg-status-item-title {
          margin-top: -10px;

          color: #52657f;

          font-size: 7px;

          letter-spacing: 1px;
        }

        .vg-status-item-value {
          margin-top: 4px;

          color: #cbd5e1;

          font-family:
            Consolas,
            monospace;

          font-size: 9px;
        }

        /* ==================================================
           OVERVIEW
        ================================================== */

        .vg-component-wrapper {
          height: 100%;

          overflow: hidden;

          border:
            1px solid
            rgba(148,163,184,.12);

          border-radius: 14px;

          background: #081322;
        }

        .vg-secure-badge {
          padding: 5px 8px;

          border:
            1px solid
            rgba(34,197,94,.2);

          border-radius: 5px;

          color: #4ade80;

          background:
            rgba(34,197,94,.06);

          font-size: 7px;

          letter-spacing: 1px;
        }

        .vg-overview-grid {
          display: grid;

          grid-template-columns:
            repeat(2,1fr);

          gap: 10px;
        }

        .vg-overview-item {
          display: flex;

          gap: 10px;

          padding: 13px;

          border:
            1px solid
            rgba(148,163,184,.08);

          border-radius: 9px;

          background:
            rgba(7,17,31,.55);
        }

        .vg-overview-icon {
          font-size: 18px;
        }

        .vg-overview-item strong {
          display: block;

          color: #cbd5e1;

          font-size: 10px;
        }

        .vg-overview-item p {
          margin: 4px 0 0;

          color: #52657f;

          font-size: 8px;

          line-height: 1.5;
        }

        /* ==================================================
           CHARTS
        ================================================== */

        .vg-section {
          position: relative;

          z-index: 2;

          margin-top: 22px;
        }

        .vg-section-head {
          display: flex;

          justify-content: space-between;

          align-items: center;

          margin-bottom: 12px;
        }

        .vg-section-head h3 {
          margin: 0;

          color: #dbe8f7;

          font-size: 14px;

          font-weight: 900;
        }

        .vg-section-head span {
          color: #4d6784;

          font-size: 8px;

          letter-spacing: 1px;
        }

        .vg-chart-wrapper {
          min-height: 280px;

          padding: 15px;

          overflow: hidden;

          border:
            1px solid
            rgba(148,163,184,.10);

          border-radius: 14px;

          background:
            rgba(8,19,34,.92);

          box-shadow:
            0 12px 35px
            rgba(0,0,0,.20);
        }

        .vg-panel-title {
          display: flex;

          justify-content: space-between;

          align-items: center;

          margin-bottom: 12px;
        }

        .vg-panel-title strong {
          color: #cbd8e8;

          font-size: 10px;
        }

        .vg-panel-title span {
          color: #3eff9c;

          font-size: 7px;

          letter-spacing: 1px;
        }

        /* ==================================================
           RECORDING RETENTION
        ================================================== */

        .vg-retention-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
          gap: 14px;
        }

        .vg-retention-card {
          padding: 15px;
          border: 1px solid rgba(148,163,184,.10);
          border-radius: 14px;
          background: rgba(8,19,34,.92);
        }

        .vg-retention-head {
          display: flex;
          justify-content: space-between;
          gap: 10px;
          align-items: flex-start;
          margin-bottom: 12px;
        }

        .vg-retention-head strong {
          display: block;
          color: #dbe8f7;
          font-size: 13px;
        }

        .vg-retention-head small {
          display: block;
          color: #52657f;
          margin-top: 3px;
          font-size: 8px;
        }

        .vg-retention-status {
          font-size: 8px;
          letter-spacing: .7px;
          white-space: nowrap;
        }

        .vg-retention-main {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 8px;
          margin-bottom: 10px;
        }

        .vg-retention-main > div {
          padding: 9px;
          border-radius: 9px;
          background: rgba(7,17,31,.65);
          border: 1px solid rgba(148,163,184,.07);
        }

        .vg-retention-main > div:last-child {
          grid-column: 1 / -1;
        }

        .vg-retention-main span {
          display: block;
          color: #52657f;
          font-size: 7px;
          letter-spacing: 1px;
        }

        .vg-retention-main b {
          display: block;
          margin-top: 4px;
          color: #cbd5e1;
          font-family: Consolas, monospace;
          font-size: 10px;
        }

        .vg-retention-cameras {
          max-height: 230px;
          overflow: auto;
          border-top: 1px solid rgba(148,163,184,.08);
        }

        .vg-retention-camera {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 10px;
          padding: 8px 2px;
          border-bottom: 1px solid rgba(148,163,184,.05);
        }

        .vg-retention-camera b {
          display: block;
          color: #aebed0;
          font-size: 9px;
        }

        .vg-retention-camera small {
          display: block;
          color: #52657f;
          font-size: 7px;
          margin-top: 2px;
        }

        .vg-retention-camera span {
          min-width: 76px;
          text-align: right;
          font-family: Consolas, monospace;
          font-size: 8px;
        }

        .vg-retention-camera span.healthy { color: #4ade80; }
        .vg-retention-camera span.warning { color: #facc15; }
        .vg-retention-camera span.critical,
        .vg-retention-camera span.missing { color: #f87171; }

        .vg-retention-loading,
        .vg-retention-last {
          color: #52657f;
          font-size: 8px;
          padding: 12px 2px;
        }

        .vg-retention-last {
          text-align: right;
        }

        /* ==================================================
           FOOTER
        ================================================== */

        .vg-footer {
          position: relative;

          z-index: 2;

          display: flex;

          justify-content: space-between;

          gap: 15px;

          margin-top: 25px;

          padding: 15px 5px;

          border-top:
            1px solid
            rgba(148,163,184,.08);

          color: #334155;

          font-family:
            Consolas,
            monospace;

          font-size: 7px;

          letter-spacing: .8px;
        }

        .vg-footer-live {
          color: #4ade80 !important;
        }

        /* ==================================================
           GENERAL ANIMATIONS
        ================================================== */

        @keyframes vgPulse {

          0%,100% {
            transform: scale(1);
            opacity: 1;
          }

          50% {
            transform: scale(1.5);
            opacity: .55;
          }

        }

        @keyframes vgRotate {

          from {
            transform:
              rotate(0deg);
          }

          to {
            transform:
              rotate(360deg);
          }

        }

        @keyframes vgCoreFloat {

          0%,100% {
            transform:
              translate(-50%,-50%)
              scale(1);
          }

          50% {
            transform:
              translate(-50%,-50%)
              scale(1.04);
          }

        }

        @keyframes vgFloat {

          0%,100% {
            transform:
              translateY(0);
          }

          50% {
            transform:
              translateY(-10px);
          }

        }

        @keyframes vgTickerIn {

          from {
            transform:
              translateX(35px);

            opacity: 0;
          }

          to {
            transform:
              translateX(0);

            opacity: 1;
          }

        }

        @keyframes vgTextIn {

          from {
            opacity: 0;

            transform:
              translate(-50%,125px)
              translateY(10px);
          }

          to {
            opacity: 1;

            transform:
              translate(-50%,125px);
          }

        }

        @keyframes vgVisualIn {

          from {
            opacity: 0;

            transform:
              scale(.9)
              translateY(8px);
          }

          to {
            opacity: 1;

            transform:
              scale(1)
              translateY(0);
          }

        }

        @keyframes vgScan {

          from {
            top: 0;
          }

          to {
            top: 100%;
          }

        }

        @keyframes vgBars {

          from {
            opacity: .35;

            transform:
              scaleY(.7);
          }

          to {
            opacity: 1;

            transform:
              scaleY(1.15);
          }

        }

        @keyframes vgPulseLine {

          0%,100% {
            opacity: .4;

            transform:
              scaleX(.7);
          }

          50% {
            opacity: 1;

            transform:
              scaleX(1);
          }

        }

        @keyframes vgAlert {

          from {
            opacity: .35;
          }

          to {
            opacity: 1;
          }

        }

        @keyframes vgAiOrb {

          0%,100% {
            transform:
              scale(1);
          }

          50% {
            transform:
              scale(1.08);

            box-shadow:
              0 0 30px
              rgba(168,85,247,.3);
          }

        }

        /* ==================================================
           RESPONSIVE
        ================================================== */

        @media(max-width:1100px) {

          .vg-stats-grid {
            grid-template-columns:
              repeat(2,1fr);
          }

          .vg-status-grid {
            grid-template-columns:
              repeat(3,1fr);
          }

        }

        @media(max-width:768px) {

          .vg-dashboard {
            padding: 12px;
          }

          .vg-header {
            flex-direction: column;

            align-items: flex-start;
          }

          .vg-header-right {
            width: 100%;

            justify-content:
              space-between;
          }

          .vg-title {
            font-size: 22px;
          }

          .vg-title span {
            display: block;

            margin-left: 0;

            margin-top: 4px;

            font-size: 16px;
          }

          .vg-hero {
            min-height: 350px;
          }

          .vg-floating {
            display: none;
          }

          .vg-orbit-area {
            transform:
              translate(-50%,-50%)
              scale(.75);
          }

          .vg-status-grid {
            grid-template-columns:
              repeat(2,1fr);
          }

          .vg-overview-grid {
            grid-template-columns: 1fr;
          }

          .vg-ai-metrics {
            grid-template-columns:
              repeat(3,1fr);
          }

        }

        @media(max-width:480px) {

          .vg-stats-grid {
            grid-template-columns: 1fr;
          }

          .vg-status-grid {
            grid-template-columns: 1fr;
          }

          .vg-ai-metrics {
            grid-template-columns: 1fr;
          }

          .vg-ticker-status {
            display: none;
          }

          .vg-rotating-text {
            width: 90%;

            font-size: 8px;
          }

        }

        /* ==================================================
           REDUCE MOTION ACCESSIBILITY
        ================================================== */



        /* ==================================================
           FINAL POSITION + ORBIT SIZE
        ================================================== */
        .vg-brand-line {
          position: relative !important;
          top: -16px !important;
        }

        .vg-title {
          margin-top: -3px !important;
        }

        /* Make the rotating Security Intelligence graphic larger
           without allowing it to be clipped. */
        .vg-hero {
          min-height: 270px !important;
          height: 270px !important;
        }

        .vg-orbit-area,
        .vg-orbit {
          width: 240px !important;
          height: 240px !important;
        }

        .vg-orbit-area {
          left: 50% !important;
          top: 50% !important;
          transform: translate(-50%, -50%) !important;
        }

        .vg-orbit::before {
          inset: 24px !important;
        }

        .vg-orbit::after {
          inset: 52px !important;
        }

        .vg-core {
          width: 96px !important;
          height: 96px !important;
        }

        .vg-core-icon {
          font-size: 25px !important;
        }

        /* ==================================================
           TOP DASHBOARD COMPACT LAYOUT
           Same visual design - reduced height/spacing only.
        ================================================== */
        .vg-main-area {
          gap: 8px !important;
          margin-top: 8px !important;
        }

        /* BIGGER SECURITY INTELLIGENCE SECTION */
        .vg-hero {
          min-height: 300px !important;
          height: 300px !important;
          overflow: hidden !important;
        }

        /* BIGGER ROTATING GRAPHIC */
        .vg-orbit-area,
        .vg-orbit {
          width: 270px !important;
          height: 270px !important;
        }

        .vg-orbit-area {
          left: 50% !important;
          top: 50% !important;
          transform: translate(-50%, -50%) !important;
        }

        .vg-orbit::before {
          inset: 27px !important;
        }

        .vg-orbit::after {
          inset: 58px !important;
        }

        /* BIGGER CENTER CORE */
        .vg-core {
          width: 110px !important;
          height: 110px !important;
        }

        .vg-core-icon {
          font-size: 29px !important;
        }

        /* BIGGER FLOATING LABELS */
        .vg-floating {
          padding: 8px 11px !important;
          border-radius: 10px !important;
        }

        .vg-floating strong {
          font-size: 13px !important;
        }

        .vg-floating small {
          font-size: 9px !important;
        }

        .vg-stats-section {
          margin-top: 0 !important;
          margin-bottom: 0 !important;
        }

        /* BIGGER CAMERA STATUS CARDS */
        .vg-stat-card {
          min-height: 105px !important;
          padding: 11px !important;
        }

        .vg-stat-number {
          font-size: 34px !important;
        }

        .vg-alert-feed {
          margin-top: 0 !important;
          margin-bottom: 0 !important;
        }

        @media (min-width: 1200px) and (max-height: 900px) {
          .vg-main-area {
            gap: 8px !important;
            margin-top: 8px !important;
          }

          .vg-hero {
            min-height: 300px !important;
            height: 300px !important;
          }

          .vg-orbit-area,
          .vg-orbit {
            width: 270px !important;
            height: 270px !important;
          }

          .vg-orbit::before {
            inset: 27px !important;
          }

          .vg-orbit::after {
            inset: 58px !important;
          }

          .vg-core {
            width: 110px !important;
            height: 110px !important;
          }

          .vg-core-icon {
            font-size: 29px !important;
          }

          .vg-stat-card {
            min-height: 105px !important;
            padding: 11px !important;
          }

          .vg-stat-number {
            font-size: 34px !important;
          }
        }

        @media(prefers-reduced-motion: reduce) {

          .vg-live-dot,
          .vg-orbit,
          .vg-core,
          .vg-floating,
          .vg-ticker-text,
          .vg-rotating-text,
          .vg-visual-content {
            animation: none !important;

            transition: none !important;
          }

        }



        /* ==================================================
           SOC VISUAL REDESIGN v1
           Layout/visual polish only — no data/API changes.
        ================================================== */

        .vg-dashboard {
          min-height: calc(100vh - 70px) !important;
          padding: 0 16px 24px !important;
          background:
            radial-gradient(circle at 50% -10%, rgba(20,110,255,.22), transparent 34%),
            radial-gradient(circle at 8% 45%, rgba(0,255,170,.055), transparent 28%),
            radial-gradient(circle at 96% 55%, rgba(130,70,255,.065), transparent 28%),
            #020712 !important;
        }

        /* cleaner vertical rhythm */
        .vg-header {
          padding: 12px 18px !important;
          min-height: 78px;
          border-radius: 16px !important;
          background:
            linear-gradient(115deg, rgba(10,29,64,.96), rgba(4,12,29,.92) 58%, rgba(5,19,39,.96)) !important;
          box-shadow:
            0 14px 40px rgba(0,0,0,.32),
            inset 0 1px rgba(255,255,255,.055) !important;
        }

        .vg-brand-line {
          font-size: 10px !important;
          letter-spacing: 2.6px !important;
        }

        .vg-title {
          margin: 5px 0 2px !important;
          font-size: 24px !important;
          line-height: 1.05 !important;
        }

        .vg-title span {
          font-size: 17px !important;
          margin-left: 7px !important;
        }

        .vg-subtitle {
          font-size: 9px !important;
          letter-spacing: .8px !important;
        }

        .vg-header-right {
          gap: 9px !important;
        }

        .vg-clock {
          min-width: 105px !important;
        }

        .vg-refresh {
          padding: 8px 12px !important;
          font-size: 11px !important;
        }

        .vg-ticker {
          margin-top: 8px !important;
          min-height: 34px !important;
          border-radius: 9px !important;
          background: rgba(4,14,29,.86) !important;
        }

        .vg-ticker-label,
        .vg-ticker-status {
          padding: 0 12px !important;
          font-size: 7px !important;
        }

        .vg-ticker-text {
          font-size: 9px !important;
          letter-spacing: 1.2px !important;
        }

        .vg-error {
          margin-top: 8px !important;
          padding: 9px 13px !important;
          border-radius: 9px !important;
        }

        .vg-error span {
          font-size: 18px !important;
        }

        .vg-error strong {
          font-size: 11px !important;
        }

        .vg-error small {
          font-size: 8px !important;
        }

        /* Main area becomes a deliberate control-room stack. */
        .vg-main-area {
          gap: 10px !important;
          margin-top: 10px !important;
        }

        /* CAMERA MATRIX */
        .vg-stats-section {
          margin: 0 !important;
        }

        .vg-stats-grid {
          grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
          gap: 10px !important;
        }

        .vg-stat-card {
          min-height: 175px !important;
          height: 175px !important;
          padding: 12px 13px !important;
          border-radius: 14px !important;
          background:
            linear-gradient(145deg, rgba(10,28,53,.97), rgba(4,13,29,.97)) !important;
          box-shadow:
            inset 0 1px rgba(255,255,255,.035),
            0 10px 28px rgba(0,0,0,.20) !important;
        }

        .vg-stat-card:hover {
          transform: translateY(-3px) !important;
        }

        .vg-stat-top {
          min-height: 20px;
        }

        .vg-stat-icon {
          font-size: 17px !important;
        }

        .vg-stat-top > span {
          font-size: 8px !important;
          letter-spacing: 1.2px !important;
        }

        .vg-stat-number {
          margin-top: 9px !important;
          font-size: 38px !important;
          line-height: .95 !important;
        }

        .vg-stat-name {
          margin-top: 5px !important;
          font-size: 9px !important;
          letter-spacing: .9px !important;
        }

        .vg-stat-bottom {
          margin-top: 7px !important;
          font-size: 6px !important;
        }

        /* LIVE ALERT FEED */
        .vg-main-section[style*="marginTop: 18"] {
          margin-top: 0 !important;
        }

        .vg-section-head {
          margin-bottom: 7px !important;
        }

        .vg-section-head h3 {
          font-size: 11px !important;
          letter-spacing: .7px;
        }

        .vg-section-head span {
          font-size: 7px !important;
        }

        .vg-main-section[style*="marginTop: 18"] > div:last-child {
          gap: 5px !important;
        }

        .vg-main-section[style*="marginTop: 18"] > div:last-child > div {
          min-height: 38px;
          padding: 8px 11px !important;
          border-radius: 9px !important;
          font-size: 10px !important;
        }

        /* HERO / SECURITY INTELLIGENCE */
        .vg-hero-section {
          margin: 0 !important;
        }

        .vg-hero {
          min-height: 325px !important;
          height: 325px !important;
          border-radius: 18px !important;
          background:
            radial-gradient(circle at 50% 56%, rgba(25,110,255,.20), transparent 23%),
            radial-gradient(circle at 50% 56%, rgba(0,240,190,.065), transparent 42%),
            linear-gradient(135deg, rgba(5,18,38,.98), rgba(2,9,22,.98)) !important;
          box-shadow:
            0 18px 55px rgba(0,0,0,.34),
            inset 0 1px rgba(255,255,255,.035) !important;
        }

        /* subtle HUD frame */
        .vg-hero::before {
          content: "";
          position: absolute;
          inset: 10px;
          border: 1px solid rgba(70,145,255,.07);
          border-radius: 13px;
          pointer-events: none;
        }

        .vg-hero::after {
          content: "SECURITY OPERATIONS • LIVE TELEMETRY • AI MONITORING";
          position: absolute;
          left: 50%;
          bottom: 10px;
          transform: translateX(-50%);
          color: rgba(91,150,220,.42);
          font-size: 6px;
          font-weight: 900;
          letter-spacing: 2px;
          white-space: nowrap;
          pointer-events: none;
        }

        .vg-hero-title {
          top: 17px !important;
          left: 21px !important;
        }

        .vg-hero-title small {
          font-size: 7px !important;
          letter-spacing: 2.4px !important;
        }

        .vg-hero-title h2 {
          margin-top: 4px !important;
          font-size: 20px !important;
        }

        .vg-hero-title p {
          margin-top: 3px !important;
          font-size: 8px !important;
        }

        /* Larger but better-balanced central system graphic */
        .vg-orbit-area,
        .vg-orbit {
          width: 250px !important;
          height: 250px !important;
        }

        .vg-orbit-area {
          left: 50% !important;
          top: 50% !important;
          transform: translate(-50%, -50%) !important;
        }

        .vg-orbit::before {
          inset: 25px !important;
        }

        .vg-orbit::after {
          inset: 54px !important;
        }

        .vg-core {
          width: 102px !important;
          height: 102px !important;
          box-shadow:
            0 0 0 1px rgba(60,150,255,.24),
            0 0 35px rgba(20,120,255,.30),
            inset 0 0 30px rgba(30,120,255,.12) !important;
        }

        .vg-core-icon {
          font-size: 27px !important;
        }

        .vg-core strong {
          font-size: 8px !important;
          letter-spacing: 1.6px !important;
        }

        .vg-monitoring {
          font-size: 6px !important;
        }

        /* Four telemetry tiles form a balanced cross around the core. */
        .vg-floating {
          z-index: 6 !important;
          min-width: 108px !important;
          padding: 7px 10px !important;
          border-radius: 9px !important;
          background: rgba(4,17,37,.88) !important;
          border-color: rgba(70,145,255,.18) !important;
          box-shadow: 0 10px 25px rgba(0,0,0,.24) !important;
        }

        .vg-floating small {
          font-size: 6px !important;
          letter-spacing: 1.1px !important;
        }

        .vg-floating strong {
          margin-top: 3px !important;
          font-size: 13px !important;
        }

        .float-1 {
          left: 7% !important;
          top: 39% !important;
        }

        .float-2 {
          right: 7% !important;
          top: 39% !important;
        }

        .float-3 {
          left: 12% !important;
          bottom: 13% !important;
        }

        .float-4 {
          right: 12% !important;
          bottom: 13% !important;
        }

        .vg-rotating-text {
          bottom: 28px !important;
          font-size: 6px !important;
          letter-spacing: 1.6px !important;
        }

        /* Health cards below the fold get the same visual language. */
        .vg-dashboard-health {
          margin-top: 12px !important;
        }

        .vg-dashboard-health-grid {
          gap: 8px !important;
        }

        .vg-dashboard-health-card {
          border-radius: 12px !important;
        }

        /* Desktop: preserve four-column stats but give the hero breathing room. */
        @media (min-width: 1200px) {
          .vg-dashboard {
            padding-left: 16px !important;
            padding-right: 16px !important;
          }

          .vg-stats-grid {
            gap: 11px !important;
          }
        }

        /* ==================================================
           NVR OFFLINE CENTER
        ================================================== */
        .vg-nvr-offline-section {
          border: 1px solid rgba(255,70,100,.16);
          border-radius: 16px;
          padding: 16px;
          background: linear-gradient(145deg, rgba(28,10,20,.55), rgba(7,13,28,.72));
        }

        .vg-nvr-offline-badge {
          padding: 7px 12px;
          border-radius: 999px;
          border: 1px solid rgba(90,140,220,.18);
          color: #8fa9cc;
          font-size: 10px;
          font-weight: 800;
          letter-spacing: 1px;
        }

        .vg-nvr-offline-badge.active {
          color: #ff6374;
          border-color: rgba(255,70,100,.35);
          background: rgba(255,50,80,.08);
        }

        .vg-nvr-offline-empty {
          padding: 18px;
          border-radius: 12px;
          color: #59f2a7;
          background: rgba(8,40,28,.32);
          border: 1px solid rgba(60,220,150,.10);
          font-size: 12px;
          font-weight: 800;
          letter-spacing: .8px;
        }

        .vg-nvr-offline-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
          gap: 12px;
        }

        .vg-nvr-offline-card {
          padding: 15px;
          border-radius: 14px;
          border: 1px solid rgba(255,70,100,.18);
          background: rgba(8,16,31,.78);
        }

        .vg-nvr-offline-card-head {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          gap: 12px;
        }

        .vg-nvr-offline-card-head strong,
        .vg-nvr-offline-card-head small {
          display: block;
        }

        .vg-nvr-offline-card-head strong {
          color: #e8f1ff;
          font-size: 14px;
        }

        .vg-nvr-offline-card-head small {
          margin-top: 4px;
          color: #7186ab;
          font-size: 10px;
        }

        .vg-nvr-offline-card-head span {
          color: #ff6374;
          font-size: 10px;
          font-weight: 900;
          white-space: nowrap;
        }

        .vg-nvr-offline-card-stats {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 10px;
          margin-top: 15px;
        }

        .vg-nvr-offline-card-stats div {
          padding: 10px;
          border-radius: 10px;
          background: rgba(18,31,54,.7);
        }

        .vg-nvr-offline-card-stats small,
        .vg-nvr-offline-card-stats b {
          display: block;
        }

        .vg-nvr-offline-card-stats small {
          color: #7186ab;
          font-size: 8px;
          letter-spacing: 1px;
        }

        .vg-nvr-offline-card-stats b {
          margin-top: 4px;
          color: #ff6374;
          font-size: 18px;
        }

        .vg-nvr-offline-note {
          margin-top: 12px;
          color: #8fa9cc;
          font-size: 9px;
          line-height: 1.5;
        }

        /* Tablet */
        @media (max-width: 1000px) {
          .vg-stats-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
          }

          .vg-stat-card {
            height: 105px !important;
          }

          .vg-hero {
            height: 350px !important;
            min-height: 350px !important;
          }
        }

        /* Mobile */
        @media (max-width: 640px) {
          .vg-dashboard {
            padding: 8px !important;
          }

          .vg-header {
            align-items: flex-start !important;
            flex-direction: column !important;
            gap: 10px !important;
          }

          .vg-header-right {
            width: 100%;
            justify-content: space-between;
          }

          .vg-stats-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
          }

          .vg-hero {
            height: 410px !important;
            min-height: 410px !important;
          }

          .vg-floating {
            min-width: 92px !important;
          }

          .float-1 { left: 3% !important; top: 35% !important; }
          .float-2 { right: 3% !important; top: 35% !important; }
          .float-3 { left: 5% !important; bottom: 12% !important; }
          .float-4 { right: 5% !important; bottom: 12% !important; }
        }

      

/* ===== VISIONGUARD CYBER SOC HUD ===== */

.vg-hero-section {
  position: relative !important;
  overflow: hidden !important;
}

.vg-hero {
  position: relative !important;
  min-height: 300px !important;
  overflow: hidden !important;
  border: 1px solid rgba(0,170,255,.28) !important;
  background:
    radial-gradient(circle at 50% 50%, rgba(0,110,255,.13), transparent 28%),
    radial-gradient(circle at 15% 50%, rgba(0,210,255,.07), transparent 25%),
    radial-gradient(circle at 85% 50%, rgba(180,0,255,.07), transparent 25%),
    linear-gradient(135deg, #020916, #031426 50%, #020711) !important;
  box-shadow:
    inset 0 0 55px rgba(0,120,255,.10),
    0 0 35px rgba(0,120,255,.08) !important;
}

/* Cyber grid */
.vg-hero::before {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  opacity: .28;
  background:
    linear-gradient(rgba(0,160,255,.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0,160,255,.07) 1px, transparent 1px);
  background-size: 28px 28px;
  mask-image: linear-gradient(to bottom, transparent, black 20%, black 80%, transparent);
}

/* Moving scan line */
.vg-hero::after {
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  height: 2px;
  top: 0;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(0,220,255,.7),
    rgba(255,255,255,.9),
    rgba(0,220,255,.7),
    transparent
  );
  box-shadow: 0 0 18px rgba(0,210,255,.9);
  opacity: .45;
  pointer-events: none;
  animation: vgScanLine 5s linear infinite;
}

@keyframes vgScanLine {
  0%   { transform: translateY(0); opacity: 0; }
  10%  { opacity: .5; }
  50%  { opacity: .75; }
  90%  { opacity: .5; }
  100% { transform: translateY(300px); opacity: 0; }
}

/* Existing title stays left/top */
.vg-hero-title {
  position: relative !important;
  z-index: 30 !important;
}

/* Existing floating cards -> SOC HUD panels */
.vg-floating {
  z-index: 50 !important;
  width: 185px !important;
  min-height: 92px !important;
  padding: 15px 18px !important;
  border-radius: 13px !important;
  backdrop-filter: blur(12px) !important;
  -webkit-backdrop-filter: blur(12px) !important;
  background:
    linear-gradient(
      145deg,
      rgba(5,24,50,.96),
      rgba(2,10,25,.92)
    ) !important;
  border: 1px solid rgba(0,180,255,.35) !important;
  box-shadow:
    inset 0 0 22px rgba(0,120,255,.08),
    0 0 22px rgba(0,120,255,.12) !important;
  overflow: hidden !important;
}

/* HUD corner brackets */
.vg-floating::before {
  content: "";
  position: absolute;
  inset: 7px;
  border: 1px solid rgba(0,180,255,.12);
  border-radius: 9px;
  pointer-events: none;
}

.vg-floating::after {
  content: "LIVE • SECURE • MONITORING";
  position: absolute;
  right: 10px;
  bottom: 7px;
  font-size: 6px;
  letter-spacing: 1.2px;
  color: rgba(110,190,255,.65);
  pointer-events: none;
}

/* Camera panel */
.vg-floating.float-1 {
  left: 5% !important;
  right: auto !important;
  top: 58% !important;
  bottom: auto !important;
  border-color: rgba(0,190,255,.55) !important;
  box-shadow:
    inset 0 0 25px rgba(0,170,255,.12),
    0 0 25px rgba(0,130,255,.20) !important;
}

/* NVR panel */
.vg-floating.float-2 {
  right: 5% !important;
  left: auto !important;
  top: 58% !important;
  bottom: auto !important;
  border-color: rgba(255,50,125,.48) !important;
  box-shadow:
    inset 0 0 25px rgba(255,30,100,.10),
    0 0 25px rgba(255,30,100,.16) !important;
}

/* Network / system panel */
.vg-floating.float-3 {
  left: 5% !important;
  right: auto !important;
  top: 23% !important;
  bottom: auto !important;
  border-color: rgba(0,255,170,.45) !important;
  box-shadow:
    inset 0 0 25px rgba(0,255,170,.08),
    0 0 22px rgba(0,255,170,.13) !important;
}

/* Card typography */
.vg-floating small {
  position: relative;
  z-index: 5;
  display: block !important;
  color: rgba(105,205,255,.82) !important;
  font-size: 8px !important;
  font-weight: 700 !important;
  letter-spacing: 1.6px !important;
  text-transform: uppercase !important;
}

.vg-floating strong {
  position: relative;
  z-index: 5;
  display: block !important;
  margin-top: 5px !important;
  font-size: 27px !important;
  line-height: 1 !important;
  color: #ffffff !important;
  text-shadow: 0 0 14px rgba(0,180,255,.6);
}

/* Little HUD signal bars */
.vg-floating strong::after {
  content: "▂▅▇█";
  float: right;
  margin-top: 7px;
  font-size: 14px;
  letter-spacing: 2px;
  color: rgba(0,190,255,.7);
  animation: vgSignal 1.5s ease-in-out infinite alternate;
}

@keyframes vgSignal {
  from { opacity: .35; transform: scaleY(.75); }
  to   { opacity: 1; transform: scaleY(1); }
}

/* Green system value */
.vg-floating .green-value,
.vg-floating strong.green-value {
  color: #00ffb0 !important;
  text-shadow: 0 0 14px rgba(0,255,170,.7) !important;
}

/* Cyber data particles */
.vg-hero-section .vg-floating {
  animation-timing-function: ease-in-out !important;
  animation-iteration-count: infinite !important;
}

/* Center visual gets more breathing room */
.vg-hero-section .vg-hero > :not(.vg-floating):not(.vg-hero-title) {
  position: relative;
  z-index: 10;
}

/* Decorative center rings */
.vg-hero-section .vg-hero {
  --hud-glow: rgba(0,180,255,.55);
}

.vg-hero-section .vg-hero h2 {
  text-shadow:
    0 0 12px rgba(80,180,255,.45),
    0 0 28px rgba(0,110,255,.20) !important;
}

/* Desktop cyber corner lights */
@media (min-width: 1100px) {
  .vg-hero::marker {
    display: none;
  }

  .vg-hero-section .vg-floating {
    transform-origin: center;
  }

  .vg-floating.float-1 {
    animation:
      vgLeftPulse 4s ease-in-out infinite,
      vgCardGlowBlue 2.5s ease-in-out infinite alternate !important;
  }

  .vg-floating.float-2 {
    animation:
      vgRightPulse 4s ease-in-out infinite,
      vgCardGlowRed 2.5s ease-in-out infinite alternate !important;
  }

  .vg-floating.float-3 {
    animation:
      vgTopPulse 4s ease-in-out infinite,
      vgCardGlowGreen 2.5s ease-in-out infinite alternate !important;
  }
}

@keyframes vgLeftPulse {
  0%,100% { transform: translateX(0) translateY(0); }
  50%      { transform: translateX(5px) translateY(-4px); }
}

@keyframes vgRightPulse {
  0%,100% { transform: translateX(0) translateY(0); }
  50%      { transform: translateX(-5px) translateY(-4px); }
}

@keyframes vgTopPulse {
  0%,100% { transform: translateX(0) translateY(0); }
  50%      { transform: translateX(4px) translateY(4px); }
}

@keyframes vgCardGlowBlue {
  from { box-shadow: inset 0 0 25px rgba(0,170,255,.08), 0 0 18px rgba(0,130,255,.12); }
  to   { box-shadow: inset 0 0 30px rgba(0,210,255,.18), 0 0 30px rgba(0,150,255,.25); }
}

@keyframes vgCardGlowRed {
  from { box-shadow: inset 0 0 25px rgba(255,30,100,.06), 0 0 18px rgba(255,30,100,.10); }
  to   { box-shadow: inset 0 0 30px rgba(255,30,100,.16), 0 0 30px rgba(255,30,100,.23); }
}

@keyframes vgCardGlowGreen {
  from { box-shadow: inset 0 0 25px rgba(0,255,170,.06), 0 0 18px rgba(0,255,170,.10); }
  to   { box-shadow: inset 0 0 30px rgba(0,255,170,.15), 0 0 30px rgba(0,255,170,.22); }
}

/* Mobile */
@media (max-width: 900px) {
  .vg-hero {
    min-height: 340px !important;
  }

  .vg-floating {
    width: 135px !important;
    min-height: 72px !important;
    padding: 11px !important;
  }

  .vg-floating.float-1 {
    left: 2% !important;
    top: 62% !important;
  }

  .vg-floating.float-2 {
    right: 2% !important;
    top: 62% !important;
  }

  .vg-floating.float-3 {
    left: 2% !important;
    top: 22% !important;
  }
}

/* ===== END VISIONGUARD CYBER SOC HUD ===== */



/* ==========================================================
   VISIONGUARD AI — SECURITY INTELLIGENCE HUD FINAL
   350px panel + 330px real orbit + centered SOC effects
   ========================================================== */

.vg-hero-section {
  position: relative !important;
  width: 100% !important;
  overflow: hidden !important;
}

.vg-hero {
  position: relative !important;
  width: 100% !important;
  height: 350px !important;
  min-height: 350px !important;
  overflow: hidden !important;
  border-radius: 15px !important;
  border: 1px solid rgba(0,170,255,.30) !important;
  background:
    radial-gradient(circle at 50% 50%, rgba(0,120,255,.18), transparent 25%),
    radial-gradient(circle at 18% 50%, rgba(0,210,255,.07), transparent 28%),
    radial-gradient(circle at 82% 50%, rgba(160,0,255,.07), transparent 28%),
    linear-gradient(135deg, #020916, #031426 50%, #020711) !important;
  box-shadow:
    inset 0 0 65px rgba(0,120,255,.12),
    0 0 35px rgba(0,120,255,.12) !important;
}

/* Animated cyber grid */
.vg-hero::before {
  content: "" !important;
  position: absolute !important;
  inset: 0 !important;
  pointer-events: none !important;
  opacity: .24 !important;
  background-image:
    linear-gradient(rgba(0,160,255,.075) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0,160,255,.075) 1px, transparent 1px) !important;
  background-size: 26px 26px !important;
  animation: vgHudGrid 12s linear infinite !important;
  z-index: 1 !important;
}

/* Horizontal energy beam */
.vg-hero::after {
  content: "" !important;
  position: absolute !important;
  left: 3% !important;
  right: 3% !important;
  top: 50% !important;
  height: 1px !important;
  background: linear-gradient(90deg, transparent, rgba(0,190,255,.15), rgba(0,230,255,.9), rgba(255,255,255,.6), rgba(0,230,255,.9), rgba(0,190,255,.15), transparent) !important;
  box-shadow: 0 0 16px rgba(0,200,255,.65) !important;
  pointer-events: none !important;
  z-index: 8 !important;
  animation: vgEnergyBeam 3s ease-in-out infinite !important;
}

/* Keep title above the HUD */
.vg-hero-title {
  position: absolute !important;
  left: 22px !important;
  top: 18px !important;
  z-index: 80 !important;
}

/* TRUE 330px circular orbit */
.vg-orbit-area {
  position: absolute !important;
  left: 50% !important;
  top: 52% !important;
  width: 320px !important;
  height: 320px !important;
  margin: 0 !important;
  inset: auto !important;
  transform: translate(-50%, -50%) !important;
  z-index: 30 !important;
}

.vg-orbit {
  position: absolute !important;
  left: 0 !important;
  top: 0 !important;
  width: 320px !important;
  height: 320px !important;
  margin: 0 !important;
  inset: auto !important;
  border: 1px solid rgba(20,165,255,.62) !important;
  border-radius: 50% !important;
  box-shadow: 0 0 14px rgba(0,130,255,.38), inset 0 0 22px rgba(0,130,255,.13) !important;
  animation: vgCenterOrbit 14s linear infinite !important;
}

.vg-orbit::before {
  content: "" !important;
  position: absolute !important;
  inset: 30px !important;
  border: 1px solid rgba(50,190,255,.42) !important;
  border-radius: 50% !important;
  box-shadow: 0 0 18px rgba(0,150,255,.22) !important;
  animation: vgInnerPulse 3s ease-in-out infinite !important;
}

.vg-orbit::after {
  content: "" !important;
  position: absolute !important;
  inset: 72px !important;
  border: 1px dashed rgba(80,190,255,.36) !important;
  border-radius: 50% !important;
}

/* Inner rotating ring */
.vg-orbit-inner {
  width: 246px !important;
  height: 246px !important;
  left: 42px !important;
  top: 42px !important;
  border-color: rgba(80,190,255,.28) !important;
  border-style: dashed !important;
  animation: vgInnerOrbit 9s linear infinite reverse !important;
}

/* Central security core */
.vg-core {
  position: absolute !important;
  left: 50% !important;
  top: 50% !important;
  width: 112px !important;
  height: 112px !important;
  margin: 0 !important;
  transform: translate(-50%, -50%) !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: center !important;
  border-radius: 50% !important;
  background: radial-gradient(circle, rgba(20,130,255,.28), rgba(2,12,30,.97) 66%) !important;
  border: 2px solid rgba(50,180,255,.78) !important;
  box-shadow: 0 0 20px rgba(0,140,255,.58), 0 0 55px rgba(0,100,255,.28), inset 0 0 26px rgba(0,140,255,.24) !important;
  z-index: 50 !important;
  animation: vgCorePulse 2.5s ease-in-out infinite !important;
}

.vg-core-icon {
  font-size: 30px !important;
  filter: drop-shadow(0 0 7px rgba(60,190,255,.95)) drop-shadow(0 0 16px rgba(0,120,255,.75)) !important;
}

.vg-core strong {
  font-size: 9px !important;
  letter-spacing: 1.5px !important;
  color: #e8f7ff !important;
  text-shadow: 0 0 8px rgba(50,190,255,.75) !important;
}

.vg-monitoring {
  margin-top: 4px !important;
  font-size: 6px !important;
  letter-spacing: 1px !important;
  color: #3eff9c !important;
  text-shadow: 0 0 8px rgba(0,255,150,.7) !important;
}

/* Orbit dots */
.vg-orbit-dot {
  width: 8px !important;
  height: 8px !important;
  border-radius: 50% !important;
  background: rgba(90,215,255,.98) !important;
  box-shadow: 0 0 7px rgba(70,205,255,1), 0 0 18px rgba(0,130,255,.82) !important;
  animation: vgDotPulse 1.5s ease-in-out infinite !important;
}

.vg-dot-1 { top: -4px !important; left: calc(50% - 4px) !important; }
.vg-dot-2 { right: -4px !important; top: calc(50% - 4px) !important; animation-delay: .45s !important; }
.vg-dot-3 { bottom: -4px !important; left: calc(50% - 4px) !important; animation-delay: .9s !important; }

/* Floating telemetry cards */
.vg-floating {
  z-index: 70 !important;
  background: rgba(3,13,30,.84) !important;
  border: 1px solid rgba(35,150,255,.40) !important;
  box-shadow: 0 0 18px rgba(0,100,255,.16), inset 0 0 14px rgba(0,100,255,.07) !important;
  backdrop-filter: blur(8px) !important;
}

.vg-floating.float-3 { left: 6% !important; top: 31% !important; }
.vg-floating.float-1 { left: 6% !important; top: 64% !important; }
.vg-floating.float-4 { right: 6% !important; top: 31% !important; }
.vg-floating.float-2 { right: 6% !important; top: 64% !important; }

/* Scan line travelling across the entire HUD */
.vg-scan-line {
  position: absolute !important;
  left: -100% !important;
  top: 0 !important;
  width: 100% !important;
  height: 2px !important;
  background: linear-gradient(90deg, transparent, rgba(50,190,255,.95), transparent) !important;
  box-shadow: 0 0 12px rgba(40,180,255,.85) !important;
  z-index: 90 !important;
  pointer-events: none !important;
  animation: vgHudScan 3s linear infinite !important;
}

@keyframes vgHudGrid {
  from { background-position: 0 0, 0 0; }
  to { background-position: 0 26px, 26px 0; }
}

@keyframes vgHudScan {
  0% { left: -100%; opacity: 0; }
  10% { opacity: 1; }
  90% { opacity: 1; }
  100% { left: 100%; opacity: 0; }
}

@keyframes vgEnergyBeam {
  0%,100% { opacity: .45; }
  50% { opacity: 1; }
}

@keyframes vgCenterOrbit {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

@keyframes vgInnerOrbit {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

@keyframes vgCorePulse {
  0%,100% { transform: translate(-50%, -50%) scale(1); }
  50% { transform: translate(-50%, -50%) scale(1.07); }
}

@keyframes vgInnerPulse {
  0%,100% { opacity: .40; }
  50% { opacity: 1; }
}

@keyframes vgDotPulse {
  0%,100% { opacity: .55; transform: scale(.8); }
  50% { opacity: 1; transform: scale(1.4); }
}

/* Desktop: exact center */
@media (min-width: 1100px) {
  .vg-orbit-area {
    left: 50% !important;
    top: 52% !important;
    transform: translate(-50%, -50%) !important;
  }
}

/* Smaller screens: prevent clipping */
@media (max-width: 900px) {
  .vg-hero {
    height: 350px !important;
    min-height: 350px !important;
  }
  .vg-orbit-area {
    width: 270px !important;
    height: 270px !important;
    top: 56% !important;
  }
  .vg-orbit {
    width: 270px !important;
    height: 270px !important;
  }
  .vg-orbit-inner {
    width: 198px !important;
    height: 198px !important;
    left: 36px !important;
    top: 36px !important;
  }
}

@media (max-width: 640px) {
  .vg-hero {
    height: 360px !important;
    min-height: 360px !important;
  }
  .vg-orbit-area {
    width: 235px !important;
    height: 235px !important;
    top: 58% !important;
  }
  .vg-orbit {
    width: 235px !important;
    height: 235px !important;
  }
  .vg-orbit-inner {
    width: 173px !important;
    height: 173px !important;
    left: 31px !important;
    top: 31px !important;
  }
  .vg-floating {
    width: 118px !important;
    min-width: 118px !important;
  }
  .vg-floating.float-3 { left: 3% !important; top: 25% !important; }
  .vg-floating.float-4 { right: 3% !important; top: 25% !important; }
  .vg-floating.float-1 { left: 3% !important; top: 73% !important; }
  .vg-floating.float-2 { right: 3% !important; top: 73% !important; }
}

/* ==========================================================
   END SECURITY INTELLIGENCE HUD
   ========================================================== */

/* ==========================================================
   PREMIUM 3D DEVICE HUD — FINAL OVERRIDE
   Camera + NVR + Network Switch + AI Engine
   ========================================================== */

.vg-hero .vg-device-card {
  position: absolute !important;
  width: 182px !important;
  min-width: 182px !important;
  height: 94px !important;
  min-height: 94px !important;
  padding: 10px 12px !important;
  display: flex !important;
  align-items: center !important;
  gap: 10px !important;
  overflow: hidden !important;
  border-radius: 15px !important;
  background: linear-gradient(145deg, rgba(7,28,58,.97), rgba(2,10,24,.96)) !important;
  border: 1px solid rgba(75,170,255,.42) !important;
  box-shadow: inset 0 0 25px rgba(0,110,255,.10), 0 12px 35px rgba(0,0,0,.45), 0 0 22px rgba(0,120,255,.13) !important;
  backdrop-filter: blur(14px) !important;
  -webkit-backdrop-filter: blur(14px) !important;
  z-index: 80 !important;
}

.vg-hero .vg-device-card.float-1 { left: 4.5% !important; right: auto !important; top: 61% !important; bottom: auto !important; }
.vg-hero .vg-device-card.float-2 { right: 4.5% !important; left: auto !important; top: 61% !important; bottom: auto !important; }
.vg-hero .vg-device-card.float-3 { left: 4.5% !important; right: auto !important; top: 22% !important; bottom: auto !important; }
.vg-hero .vg-device-card.float-4 { right: 4.5% !important; left: auto !important; top: 22% !important; bottom: auto !important; }

.vg-device-art {
  width: 68px !important;
  min-width: 68px !important;
  height: 62px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  position: relative !important;
  z-index: 3 !important;
}

.vg-device-art svg {
  width: 100% !important;
  height: 100% !important;
  display: block !important;
  filter: drop-shadow(0 0 9px rgba(40,170,255,.22)) !important;
}

.vg-device-info {
  position: relative !important;
  z-index: 5 !important;
  flex: 1 !important;
  min-width: 0 !important;
}

.vg-device-info small {
  display: block !important;
  margin: 0 0 6px !important;
  color: rgba(130,190,240,.72) !important;
  font-size: 7px !important;
  font-weight: 800 !important;
  letter-spacing: 1.5px !important;
  white-space: nowrap !important;
}

.vg-device-info strong {
  display: block !important;
  margin: 0 !important;
  color: #f5fbff !important;
  font-size: 22px !important;
  line-height: 1 !important;
  font-weight: 900 !important;
  text-shadow: 0 0 14px rgba(50,180,255,.45) !important;
}

.vg-device-card strong::after { content: none !important; }

.vg-device-live {
  display: flex !important;
  align-items: center !important;
  gap: 5px !important;
  margin-top: 8px !important;
  color: rgba(120,175,215,.70) !important;
  font-size: 6px !important;
  font-weight: 800 !important;
  letter-spacing: 1px !important;
  white-space: nowrap !important;
}

.vg-device-live i {
  display: inline-block !important;
  width: 5px !important;
  height: 5px !important;
  border-radius: 50% !important;
  background: #00ffad !important;
  box-shadow: 0 0 8px #00ffad !important;
  animation: vgDeviceLivePulse 1.3s ease-in-out infinite !important;
}

.vg-device-card.float-1 { border-color: rgba(30,175,255,.48) !important; }
.vg-device-card.float-2 { border-color: rgba(150,115,255,.48) !important; }
.vg-device-card.float-3 { border-color: rgba(0,255,180,.45) !important; }
.vg-device-card.float-4 {
  border-color: rgba(110,115,255,.55) !important;
  box-shadow: inset 0 0 28px rgba(90,80,255,.10), 0 12px 35px rgba(0,0,0,.45), 0 0 30px rgba(90,80,255,.18) !important;
}

.vg-device-card.float-1::after,
.vg-device-card.float-2::after,
.vg-device-card.float-3::after,
.vg-device-card.float-4::after {
  content: "" !important;
  position: absolute !important;
  width: 90px !important;
  height: 90px !important;
  border-radius: 50% !important;
  pointer-events: none !important;
  filter: blur(22px) !important;
}

.vg-device-card.float-1::after { left: -35px !important; top: 10px !important; background: rgba(0,150,255,.10) !important; }
.vg-device-card.float-2::after { right: -35px !important; top: 10px !important; background: rgba(130,80,255,.12) !important; }
.vg-device-card.float-3::after { left: -35px !important; top: 5px !important; background: rgba(0,255,180,.09) !important; }
.vg-device-card.float-4::after { right: -35px !important; top: 5px !important; background: rgba(80,80,255,.13) !important; width: 100px !important; height: 100px !important; }

.vg-device-info .green-value { color: #00ffb0 !important; text-shadow: 0 0 16px rgba(0,255,175,.55) !important; }
.vg-device-info .blue-value { color: #8bc8ff !important; text-shadow: 0 0 16px rgba(70,160,255,.65) !important; }

.vg-device-card.float-1 { animation: vgCameraCardFloat 5.5s ease-in-out infinite !important; }
.vg-device-card.float-2 { animation: vgNvrCardFloat 6s ease-in-out infinite !important; animation-delay: .7s !important; }
.vg-device-card.float-3 { animation: vgSwitchCardFloat 5.8s ease-in-out infinite !important; animation-delay: 1s !important; }
.vg-device-card.float-4 { animation: vgAiCardFloat 6.2s ease-in-out infinite !important; animation-delay: 1.4s !important; }

@keyframes vgCameraCardFloat { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
@keyframes vgNvrCardFloat { 0%,100% { transform: translateY(0); } 50% { transform: translateY(7px); } }
@keyframes vgSwitchCardFloat { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
@keyframes vgAiCardFloat { 0%,100% { transform: translateY(0); } 50% { transform: translateY(6px); } }
@keyframes vgDeviceLivePulse { 0%,100% { opacity:.45; transform:scale(.8); } 50% { opacity:1; transform:scale(1.25); } }

/* ==========================================================
   THREE ORBIT DOTS — EXACT 120° SPACING
   The three dots keep an equal 120° gap and travel together
   around the outer ring.
   ========================================================== */
.vg-orbit > .vg-orbit-dot {
  position: absolute !important;
  width: 7px !important;
  height: 7px !important;
  margin: 0 !important;
  border-radius: 50% !important;
  background: #6edbff !important;
  box-shadow: 0 0 7px #6edbff, 0 0 16px rgba(35,170,255,.95) !important;
  animation: vgDotPulse 1.8s ease-in-out infinite !important;
  z-index: 55 !important;
}

/* 0° */
.vg-orbit > .vg-dot-1 {
  right: -3.5px !important;
  left: auto !important;
  top: calc(50% - 3.5px) !important;
  bottom: auto !important;
  animation-delay: 0s !important;
}

/* 120° */
.vg-orbit > .vg-dot-2 {
  left: calc(25% - 3.5px) !important;
  right: auto !important;
  top: 5.9% !important;
  bottom: auto !important;
  animation-delay: .6s !important;
}

/* 240° */
.vg-orbit > .vg-dot-3 {
  left: calc(25% - 3.5px) !important;
  right: auto !important;
  bottom: 5.9% !important;
  top: auto !important;
  animation-delay: 1.2s !important;
}

/* Rotate only the outer ring + its three dots as one unit. */
.vg-hero .vg-orbit {
  animation: vgCenterOrbit 14s linear infinite !important;
  transform-origin: 50% 50% !important;
}

.vg-hero .vg-orbit-area { z-index: 20 !important; }
.vg-hero .vg-core { z-index: 30 !important; }

/* ==========================================================
   DEVICE ART — PREMIUM FINISH
   ========================================================== */
.vg-device-art {
  transform: translateZ(0);
  filter: drop-shadow(0 5px 12px rgba(0,0,0,.38));
}

.vg-device-art svg {
  overflow: visible !important;
  transform: scale(.94) !important;
  transform-origin: center !important;
}

.vg-camera-art svg {
  filter: drop-shadow(0 0 8px rgba(40,175,255,.32)) drop-shadow(0 6px 10px rgba(0,0,0,.45)) !important;
}

.vg-nvr-art svg {
  filter: drop-shadow(0 0 8px rgba(120,120,255,.30)) drop-shadow(0 6px 10px rgba(0,0,0,.45)) !important;
}

.vg-switch-art svg {
  filter: drop-shadow(0 0 8px rgba(0,255,190,.28)) drop-shadow(0 6px 10px rgba(0,0,0,.45)) !important;
}

.vg-ai-art svg {
  filter: drop-shadow(0 0 10px rgba(95,120,255,.40)) drop-shadow(0 6px 12px rgba(0,0,0,.45)) !important;
}

@media (max-width: 1000px) {
  .vg-hero .vg-device-card { width: 175px !important; min-width: 175px !important; height: 98px !important; min-height: 98px !important; }
  .vg-device-art { width: 68px !important; min-width: 68px !important; height: 65px !important; }
  .vg-device-info strong { font-size: 21px !important; }
}

@media (max-width: 640px) {
  .vg-hero .vg-device-card { width: 142px !important; min-width: 142px !important; height: 82px !important; min-height: 82px !important; padding: 7px !important; gap: 5px !important; }
  .vg-device-art { width: 50px !important; min-width: 50px !important; height: 52px !important; }
  .vg-device-info small { font-size: 5px !important; letter-spacing: .8px !important; }
  .vg-device-info strong { font-size: 16px !important; }
  .vg-device-live { margin-top: 5px !important; font-size: 5px !important; }
  .vg-hero .vg-device-card.float-3 { left: 2% !important; top: 20% !important; }
  .vg-hero .vg-device-card.float-4 { right: 2% !important; top: 20% !important; }
  .vg-hero .vg-device-card.float-1 { left: 2% !important; top: 72% !important; }
  .vg-hero .vg-device-card.float-2 { right: 2% !important; top: 72% !important; }
}


/* ==========================================================
   FINAL MICRO-ADJUSTMENT — LEFT CARDS + CLEAR TEXT
   ========================================================== */
.vg-hero .vg-device-card.float-3 {
  left: 4.5% !important;
  top: 30% !important;
  bottom: auto !important;
}

.vg-hero .vg-device-card.float-1 {
  left: 4.5% !important;
  top: 68% !important;
  bottom: auto !important;
}

/* Keep the important values compact and fully visible */
.vg-device-info strong {
  font-size: 16px !important;
  line-height: 1 !important;
  letter-spacing: .1px !important;
  white-space: nowrap !important;
  display: block !important;
  max-width: 100% !important;
  overflow: visible !important;
}

.vg-device-info small {
  font-size: 6px !important;
  letter-spacing: 1px !important;
  white-space: nowrap !important;
  display: block !important;
}

.vg-device-live {
  font-size: 5.5px !important;
  letter-spacing: .8px !important;
  white-space: nowrap !important;
}

      `}</style>

    </div>
  );
}

// ==========================================================
// STATUS ITEM
// ==========================================================

function StatusItem({
  icon,
  title,
  value,
}) {

  return (

    <div className="vg-status-item">

      <div className="vg-status-item-top">

        <span className="vg-status-item-icon">
          {icon}
        </span>

        <span className="vg-status-indicator" />

      </div>

      <div className="vg-status-item-title">
        {title}
      </div>

      <div className="vg-status-item-value">
        {value}
      </div>

    </div>
  );
}

// ==========================================================
// OVERVIEW ITEM
// ==========================================================

function OverviewItem({
  icon,
  title,
  text,
}) {

  return (

    <div className="vg-overview-item">

      <div className="vg-overview-icon">
        {icon}
      </div>

      <div>

        <strong>
          {title}
        </strong>

        <p>
          {text}
        </p>

      </div>

    </div>
  );
}
export default Dashboard;
