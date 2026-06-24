const mongoose = require("mongoose");

// تعريف Patient Schema
const patientSchema = new mongoose.Schema({
    name: { type: String, required: true },
    age: Number,
    gender: String,
    history: String
});

const Patient = mongoose.model("Patient", patientSchema);

// الاتصال بـ MongoDB Atlas
mongoose.connect("mongodb+srv://habiba:yhhs123456789@cluster0.waejugo.mongodb.net/smartLab?retryWrites=true&w=majority")
.then(async () => {
    console.log("MongoDB Connected Successfully ✅");

    // إنشاء مريض تجريبي
    const newPatient = new Patient({
        name: "أحمد",
        age: 30,
        gender: "Male",
        history: "No previous conditions"
    });

    const savedPatient = await newPatient.save();
    console.log("✅ Patient saved:", savedPatient);

    mongoose.connection.close(); // غلق الاتصال بعد الإضافة
})
.catch(err => console.log("❌ Connection error:", err));