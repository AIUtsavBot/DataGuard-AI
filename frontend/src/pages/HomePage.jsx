import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
    Box,
    Typography,
    Grid,
    Card,
    CardContent,
    Button,
    Paper,
    LinearProgress,
    Stepper,
    Step,
    StepLabel,
} from '@mui/material';
import {
    CloudUpload,
    Security,
    Speed,
    AutoAwesome,
    Build,
    TrendingUp,
    CheckCircle,
} from '@mui/icons-material';
import FileUploadComponent from '../components/FileUpload/FileUpload';

const features = [
    {
        icon: <Security sx={{ fontSize: 40, color: '#1976d2' }} />,
        title: 'Schema Guardian',
        description: 'Validates schema integrity and detects breaking changes automatically',
    },
    {
        icon: <TrendingUp sx={{ fontSize: 40, color: '#2e7d32' }} />,
        title: 'Drift Detector',
        description: 'Statistical monitoring with SPC, KS tests, and anomaly detection',
    },
    {
        icon: <AutoAwesome sx={{ fontSize: 40, color: '#9c27b0' }} />,
        title: 'Semantic Validator',
        description: 'LLM-powered context-aware validation using GPT-4',
    },
    {
        icon: <Build sx={{ fontSize: 40, color: '#ed6c02' }} />,
        title: 'Auto-Repair',
        description: 'ML-based automatic data repair with confidence scoring',
    },
    {
        icon: <Speed sx={{ fontSize: 40, color: '#d32f2f' }} />,
        title: 'Quality Scorer',
        description: 'Multi-dimensional quality assessment across 6 dimensions',
    },
    {
        icon: <CloudUpload sx={{ fontSize: 40, color: '#0288d1' }} />,
        title: 'Real-time Processing',
        description: 'Process 100K+ records in under 5 minutes',
    },
];

const pipelineSteps = [
    'Uploading File',
    'Schema Guardian',
    'Drift Detector',
    'Semantic Validator',
    'Auto-Repair',
    'Quality Scorer',
];

function HomePage() {
    const navigate = useNavigate();
    const [uploading, setUploading] = useState(false);
    const [activeStep, setActiveStep] = useState(0);
    const [stepInterval, setStepIntervalId] = useState(null);

    // Simulate step progression during the upload+validate call
    const startStepProgress = () => {
        setActiveStep(0);
        setUploading(true);
        let step = 0;
        const interval = setInterval(() => {
            step++;
            if (step < pipelineSteps.length) {
                setActiveStep(step);
            }
        }, 1500); // Advance steps every 1.5s
        setStepIntervalId(interval);
    };

    const stopStepProgress = () => {
        if (stepInterval) {
            clearInterval(stepInterval);
            setStepIntervalId(null);
        }
        setActiveStep(pipelineSteps.length); // Show all complete
    };

    const handleUploadSuccess = (result) => {
        stopStepProgress();
        // Small delay to show the completed state before navigating
        setTimeout(() => {
            setUploading(false);
            navigate(`/validations/${result.validation_id}`);
        }, 800);
    };

    const handleUploadEnd = () => {
        // Only called on error; on success handleUploadSuccess handles it
        stopStepProgress();
        setTimeout(() => setUploading(false), 500);
    };

    return (
        <Box>
            {/* Hero Section */}
            <Paper
                elevation={0}
                sx={{
                    background: 'linear-gradient(135deg, #1976d2 0%, #42a5f5 100%)',
                    color: 'white',
                    p: 6,
                    borderRadius: 3,
                    mb: 4,
                }}
            >
                <Typography variant="h2" gutterBottom sx={{ fontWeight: 700 }}>
                    DataGuard AI
                </Typography>
                <Typography variant="h5" sx={{ mb: 4, opacity: 0.95 }}>
                    Autonomous Multi-Agent Data Quality Assurance System
                </Typography>
                <Typography variant="body1" sx={{ mb: 3, maxWidth: 800, opacity: 0.9 }}>
                    Ensure data quality for enterprise AI workloads with our coordinated team of specialized AI agents.
                    Validate, repair, and certify your data BEFORE it reaches production.
                </Typography>

                {/* Upload Section */}
                <Box sx={{ mt: 4 }}>
                    {!uploading ? (
                        <FileUploadComponent
                            onUploadSuccess={handleUploadSuccess}
                            onUploadStart={startStepProgress}
                            onUploadEnd={handleUploadEnd}
                        />
                    ) : (
                        <Paper sx={{ p: 4, borderRadius: 2, bgcolor: 'rgba(255,255,255,0.12)' }} elevation={0}>
                            <Typography variant="h6" gutterBottom sx={{ color: 'white', mb: 3 }}>
                                🔄 Processing Your Dataset...
                            </Typography>
                            <Stepper activeStep={activeStep} alternativeLabel sx={{
                                '& .MuiStepLabel-label': { color: 'rgba(255,255,255,0.7)', fontSize: '0.75rem' },
                                '& .MuiStepLabel-label.Mui-active': { color: 'white', fontWeight: 600 },
                                '& .MuiStepLabel-label.Mui-completed': { color: 'rgba(255,255,255,0.9)' },
                                '& .MuiStepIcon-root': { color: 'rgba(255,255,255,0.3)' },
                                '& .MuiStepIcon-root.Mui-active': { color: 'white' },
                                '& .MuiStepIcon-root.Mui-completed': { color: '#66bb6a' },
                            }}>
                                {pipelineSteps.map((label) => (
                                    <Step key={label}>
                                        <StepLabel>{label}</StepLabel>
                                    </Step>
                                ))}
                            </Stepper>
                            <LinearProgress
                                sx={{
                                    mt: 3,
                                    height: 6,
                                    borderRadius: 3,
                                    bgcolor: 'rgba(255,255,255,0.15)',
                                    '& .MuiLinearProgress-bar': { bgcolor: 'white' },
                                }}
                            />
                            <Typography variant="body2" sx={{ mt: 2, color: 'rgba(255,255,255,0.8)', textAlign: 'center' }}>
                                Running 5 AI agents on your data — this may take a moment for large datasets
                            </Typography>
                        </Paper>
                    )}
                </Box>
            </Paper>

            {/* Features Grid */}
            <Typography variant="h4" gutterBottom sx={{ mb: 3, fontWeight: 600 }}>
                AI-Powered Quality Agents
            </Typography>

            <Grid container spacing={3} sx={{ mb: 4 }}>
                {features.map((feature, index) => (
                    <Grid item xs={12} sm={6} md={4} key={index}>
                        <Card
                            sx={{
                                height: '100%',
                                transition: 'transform 0.2s, box-shadow 0.2s',
                                '&:hover': {
                                    transform: 'translateY(-4px)',
                                    boxShadow: 4,
                                },
                            }}
                        >
                            <CardContent sx={{ textAlign: 'center', p: 3 }}>
                                <Box sx={{ mb: 2 }}>{feature.icon}</Box>
                                <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                                    {feature.title}
                                </Typography>
                                <Typography variant="body2" color="text.secondary">
                                    {feature.description}
                                </Typography>
                            </CardContent>
                        </Card>
                    </Grid>
                ))}
            </Grid>

            {/* Stats Section */}
            <Paper sx={{ p: 4, borderRadius: 3, background: '#f5f7fa' }} elevation={0}>
                <Grid container spacing={4}>
                    <Grid item xs={12} sm={4}>
                        <Box sx={{ textAlign: 'center' }}>
                            <Typography variant="h3" sx={{ fontWeight: 700, color: '#1976d2' }}>
                                95%+
                            </Typography>
                            <Typography variant="body1" color="text.secondary">
                                Detection Accuracy
                            </Typography>
                        </Box>
                    </Grid>
                    <Grid item xs={12} sm={4}>
                        <Box sx={{ textAlign: 'center' }}>
                            <Typography variant="h3" sx={{ fontWeight: 700, color: '#2e7d32' }}>
                                &lt;5 min
                            </Typography>
                            <Typography variant="body1" color="text.secondary">
                                100K Records Processing
                            </Typography>
                        </Box>
                    </Grid>
                    <Grid item xs={12} sm={4}>
                        <Box sx={{ textAlign: 'center' }}>
                            <Typography variant="h3" sx={{ fontWeight: 700, color: '#9c27b0' }}>
                                80%+
                            </Typography>
                            <Typography variant="body1" color="text.secondary">
                                Auto-Repair Success Rate
                            </Typography>
                        </Box>
                    </Grid>
                </Grid>
            </Paper>

            {/* CTA Section */}
            <Box sx={{ textAlign: 'center', mt: 6 }}>
                <Typography variant="h5" gutterBottom sx={{ fontWeight: 600 }}>
                    Ready to ensure your data quality?
                </Typography>
                <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
                    Upload your dataset or view existing validation runs
                </Typography>
                <Button
                    variant="contained"
                    size="large"
                    onClick={() => navigate('/validations')}
                    sx={{ px: 4, py: 1.5, fontSize: '1.1rem' }}
                >
                    View All Validations
                </Button>
            </Box>
        </Box>
    );
}

export default HomePage;

