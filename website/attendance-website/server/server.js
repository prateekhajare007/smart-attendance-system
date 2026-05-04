import express from "express";
import mongoose from "mongoose";
import cors from "cors";

const app = express();
app.use(cors());
app.use(express.json());

// 🔌 MongoDB Connection
mongoose.connect("mongodb://localhost:27017/attendance_system", {
    useNewUrlParser: true,
    useUnifiedTopology: true
})
.then(() => console.log("MongoDB Connected ✅"))
.catch(err => console.log(err));

// 📦 Schema
const attendanceSchema = new mongoose.Schema({
    name: String,
    subject: String,
    date: String,
    time: String
});

const Attendance = mongoose.model("Attendance", attendanceSchema, "be_entc");

// ===============================
// GET attendance by date
// ===============================
app.get("/attendance/:date", async (req, res) => {
    try {
        const date = req.params.date;

        const data = await Attendance.aggregate([
            {
                $match: { date: date }
            },
            {
                $group: {
                    _id: "$subject",
                    students: { $addToSet: "$name" }
                }
            },
            {
                $project: {
                    _id: 0,
                    subject: "$_id",
                    students: 1
                }
            }
        ]);

        res.json(data);

    } catch (err) {
        console.error(err);
        res.status(500).json({ error: "Server error" });
    }
});
// ===============================
// ADD attendance
// ===============================
app.post("/attendance", async (req, res) => {
    const newRecord = new Attendance(req.body);
    await newRecord.save();
    res.json({ message: "Added" });
});

// ===============================
// DELETE attendance
// ===============================
app.delete("/attendance/:id", async (req, res) => {
    await Attendance.findByIdAndDelete(req.params.id);
    res.json({ message: "Deleted" });
});

app.listen(5000, () => console.log("Server running on port 5000 🚀"));