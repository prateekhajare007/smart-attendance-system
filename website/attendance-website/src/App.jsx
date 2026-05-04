import React, { useState } from "react";
import axios from "axios";
import { Container, Row, Col, Card, Form, Button, Table, Badge, Alert, Spinner } from "react-bootstrap";

const ROLES = ["Student", "Professor"];
const roleColors = { Student: "primary", Professor: "success" };

function App() {
  const [date, setDate] = useState("");
  const [data, setData] = useState([]);
  const [role, setRole] = useState("Student");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [deletingId, setDeletingId] = useState(null);

  const fetchAttendance = async () => {
    if (!date) {
      setError("Please select a date before viewing attendance.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      const res = await axios.get(`http://localhost:5000/attendance/${date}`);
      setData(res.data);
      if (res.data.length === 0) setError("No attendance records found for this date.");
    } catch (err) {
      setError("Failed to fetch attendance. Please check the server.");
    } finally {
      setLoading(false);
    }
  };

  const deleteRecord = async (id) => {
    setDeletingId(id);
    try {
      await axios.delete(`http://localhost:5000/attendance/${id}`);
      fetchAttendance();
    } catch {
      setError("Failed to delete the record.");
    } finally {
      setDeletingId(null);
    }
  };

  const today = new Date().toISOString().split("T")[0];

  return (
    <div style={{ minHeight: "100vh", background: "linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #0f2744 100%)", paddingBottom: "3rem" }}>
      {/* Header */}
      <div style={{ background: "rgba(255,255,255,0.04)", borderBottom: "1px solid rgba(255,255,255,0.08)", padding: "1rem 0", marginBottom: "2.5rem" }}>
        <Container>
          <Row className="align-items-center">
            <Col>
              <div className="d-flex align-items-center gap-3">
                <div style={{ width: 44, height: 44, borderRadius: 12, background: "linear-gradient(135deg, #3b82f6, #6366f1)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 22 }}>
                  🎓
                </div>
                <div>
                  <h4 className="mb-0 fw-bold" style={{ color: "#f1f5f9" }}>Smart Attendance</h4>
                  <small style={{ color: "#64748b" }}>Track & manage lecture attendance</small>
                </div>
              </div>
            </Col>
            <Col xs="auto">
              {ROLES.map((r) => (
                <Button key={r} variant={role === r ? roleColors[r] : "outline-secondary"} size="sm" onClick={() => setRole(r)} style={{ margin: "0 5px" }}>
                  {r === "Student" ? "👤" : "🧑‍🏫"} {r}
                </Button>
              ))}
            </Col>
          </Row>
        </Container>
      </div>

      <Container>
        {/* Filter Card */}
        <Card className="mb-4 border-0" style={{ background: "rgba(255,255,255,0.05)", borderRadius: 16 }}>
          <Card.Body className="p-4">
            <Row className="align-items-end g-3">
              <Col md={4}>
                <Form.Label className="fw-semibold mb-1" style={{ color: "#94a3b8", fontSize: 13 }}>SELECT DATE</Form.Label>
                <Form.Control type="date" max={today} value={date} onChange={(e) => { setDate(e.target.value); setError(""); }} />
              </Col>
              <Col md={3}>
                <Form.Label className="fw-semibold mb-1" style={{ color: "#94a3b8", fontSize: 13 }}>VIEWING AS</Form.Label>
                <Badge bg={roleColors[role]} className="px-3 py-2" style={{ fontSize: 14, borderRadius: 8 }}>
                  {role === "Student" ? "👤" : "🧑‍🏫"} {role}
                </Badge>
              </Col>
              <Col md="auto" className="ms-auto">
                <Button variant="primary" onClick={fetchAttendance} disabled={loading} style={{ background: "linear-gradient(135deg, #3b82f6, #6366f1)", border: "none", borderRadius: 10, padding: "10px 28px" }}>
                  {loading ? <><Spinner animation="border" size="sm" className="me-2" /> Loading...</> : "🔍 View Attendance"}
                </Button>
              </Col>
            </Row>
          </Card.Body>
        </Card>

        {/* Error Alert */}
        {error && <Alert variant="warning" style={{ background: "rgba(251,191,36,0.1)", color: "#fbbf24", borderRadius: 12 }}>⚠️ {error}</Alert>}

        {/* Stats Row */}
        {data.length > 0 && (
          <Row className="g-3 mb-4">
            {[
              { label: "Total Records", value: data.length, icon: "📋", color: "#3b82f6" },
              { label: "Unique Subjects", value: [...new Set(data.map((d) => d.subject))].length, icon: "📚", color: "#10b981" },
              { label: "Date", value: date ? new Date(date).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }) : "—", icon: "📅", color: "#f59e0b" },
            ].map((stat) => (
              <Col md={4} key={stat.label}>
                <Card className="border-0 h-100" style={{ background: "rgba(255,255,255,0.04)", borderRadius: 14 }}>
                  <Card.Body className="d-flex align-items-center gap-3 p-3">
                    <div style={{ width: 44, height: 44, borderRadius: 10, background: `${stat.color}22`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 20 }}>{stat.icon}</div>
                    <div>
                      <div style={{ color: "#64748b", fontSize: 12, fontWeight: 600 }}>{stat.label.toUpperCase()}</div>
                      <div style={{ color: "#f1f5f9", fontSize: 20, fontWeight: 700 }}>{stat.value}</div>
                    </div>
                  </Card.Body>
                </Card>
              </Col>
            ))}
          </Row>
        )}

        {/* Attendance Table */}
        {data.length > 0 && (
          <Card className="border-0" style={{ background: "rgba(255,255,255,0.04)", borderRadius: 16, overflow: "hidden" }}>
            <Card.Header className="px-4 py-3" style={{ background: "rgba(255,255,255,0.03)" }}>
              <span style={{ color: "#f1f5f9", fontWeight: 700 }}>📋 Attendance Records</span>
            </Card.Header>
            <div style={{ overflowX: "auto" }}>
              <Table className="mb-0" style={{ color: "#cbd5e1" }}>
                <thead>
                  <tr style={{ background: "rgba(255,255,255,0.05)" }}>
                    {["#", "Name", "Subject", "Time"].map((h) => (
                      <th key={h} style={{ color: "#64748b", fontWeight: 700, fontSize: 12, padding: "14px 20px" }}>{h}</th>
                    ))}
                    {role === "Professor" && <th style={{ color: "#64748b", fontWeight: 700, fontSize: 12, padding: "14px 20px" }}>ACTION</th>}
                  </tr>
                </thead>
                <tbody>
  {data.map((lecture, idx) => (
    <tr key={idx}>
      <td style={{ padding: "14px 20px" }}>{idx + 1}</td>

      {/* SUBJECT */}
      <td style={{ padding: "14px 20px" }}>
        <Badge style={{ background: "rgba(99,102,241,0.18)", color: "#a5b4fc" }}>
          {lecture.subject}
        </Badge>
      </td>

      {/* STUDENTS */}
      <td style={{ padding: "14px 20px" }}>
        {lecture.students.map((student, i) => (
          <div key={i} className="d-flex align-items-center gap-2 mb-1">
            <div
              style={{
                width: 28,
                height: 28,
                borderRadius: "50%",
                background: `hsl(${student.charCodeAt(0) * 5}, 60%, 25%)`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: 12,
                fontWeight: 700,
                color: "#fff"
              }}
            >
              {student[0].toUpperCase()}
            </div>
            <span>{student}</span>
          </div>
        ))}
      </td>
    </tr>
  ))}
</tbody>
              </Table>
            </div>
          </Card>
        )}

        {/* Empty State */}
        {!loading && data.length === 0 && !error && (
          <div className="text-center py-5" style={{ color: "#475569" }}>
            <div style={{ fontSize: 64, marginBottom: 16 }}>📅</div>
            <h5 style={{ color: "#64748b", fontWeight: 600 }}>Select a date and click View</h5>
            <p style={{ fontSize: 14 }}>Attendance records will appear here.</p>
          </div>
        )}
      </Container>
    </div>
  );
}

export default App;