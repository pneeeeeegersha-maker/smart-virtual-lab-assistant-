const mongoose = require("mongoose");

const patientSchema = new mongoose.Schema({
    name: String,
    age: Number,
    gender: String,
    history: String,
    files: [{ fileName: String, fileType: String, url: String }],
    reports: [{ type: mongoose.Schema.Types.ObjectId, ref: "AIReport" }]
});

const labResultSchema = new mongoose.Schema({
    patientId: { type: mongoose.Schema.Types.ObjectId, ref: "Patient" },
    fileName: String,
    type: String,
    result: String,
    date: { type: Date, default: Date.now }
});

const aiReportSchema = new mongoose.Schema({
    patientId: { type: mongoose.Schema.Types.ObjectId, ref: "Patient" },
    fileName: String,
    manualLabs: Object,
    diagnosis: { en: String, ar: String },
    riskLevel: String,
    confidence: Number,
    detailedReport: { en: String, ar: String }, // أضفناه
    predictedDiseases: [String],
    doctorRecommendation: String,
    sideEffects: [String],
    recommendations: [String],
    references: [String],
    similarCases: [String],
    flowchart: Object, // بدل flowchartData عشان يتوافق مع الكود
    date: { type: Date, default: Date.now }
});

const messageSchema = new mongoose.Schema({
    patientId: { type: mongoose.Schema.Types.ObjectId, ref: "Patient" },
    message: String,
    date: { type: Date, default: Date.now }
});

module.exports = {
    Patient: mongoose.model("Patient", patientSchema),
    LabResult: mongoose.model("LabResult", labResultSchema),
    AIReport: mongoose.model("AIReport", aiReportSchema),
    Message: mongoose.model("Message", messageSchema)
};