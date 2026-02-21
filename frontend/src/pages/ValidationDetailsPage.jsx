import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
    Box,
    Typography,
    Paper,
    Grid,
    Card,
    CardContent,
    Tabs,
    Tab,
    Chip,
    Alert,
    Button,
    CircularProgress,
    Divider,
    List,
    ListItem,
    ListItemText,
    ListItemIcon,
    Table,
    TableBody,
    TableCell,
    TableContainer,
    TableHead,
    TableRow,
    LinearProgress,
    Collapse,
    IconButton,
    Tooltip,
} from '@mui/material';
import {
    Security,
    TrendingUp,
    AutoAwesome,
    Build,
    Speed,
    CheckCircle,
    Warning,
    Error as ErrorIcon,
    Info,
    ArrowBack,
    PlayArrow,
    Replay,
    ExpandMore,
    ExpandLess,
    DataObject,
    Assessment,
    SwapHoriz,
} from '@mui/icons-material';
import { apiService } from '../services/api';
import { formatDistanceToNow } from 'date-fns';
import {
    QualityRadarChart, QualityDimensionsBar, ColumnStatsChart,
    NullPercentageChart, UniqueValuesChart, DataTypePie,
    SemanticPieChart, RepairsByTypePie, UniquenessDonut,
} from '../components/Charts/ValidationCharts';

const severityIcons = {
    low: <Info color="info" />,
    medium: <Warning color="warning" />,
    high: <ErrorIcon color="error" />,
    critical: <ErrorIcon sx={{ color: '#d32f2f' }} />,
};

const severityColors = {
    low: 'info',
    medium: 'warning',
    high: 'error',
    critical: 'error',
};

function TabPanel({ children, value, index }) {
    return (
        <div hidden={value !== index}>
            {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
        </div>
    );
}

/* Quality gauge for the quality tab */
function QualityGauge({ label, score, color }) {
    return (
        <Card sx={{ height: '100%' }}>
            <CardContent>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                    {label}
                </Typography>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                    <Typography variant="h4" sx={{ fontWeight: 700, color }}>
                        {typeof score === 'number' ? score.toFixed(1) : '—'}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">/100</Typography>
                </Box>
                <LinearProgress
                    variant="determinate"
                    value={typeof score === 'number' ? Math.min(score, 100) : 0}
                    sx={{
                        height: 8,
                        borderRadius: 4,
                        bgcolor: 'rgba(0,0,0,0.08)',
                        '& .MuiLinearProgress-bar': { bgcolor: color, borderRadius: 4 },
                    }}
                />
            </CardContent>
        </Card>
    );
}

function getScoreColor(score) {
    if (score >= 90) return '#2e7d32';
    if (score >= 75) return '#1976d2';
    if (score >= 60) return '#ed6c02';
    return '#d32f2f';
}

function ValidationDetailsPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [validation, setValidation] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [tabValue, setTabValue] = useState(0);
    const [validating, setValidating] = useState(false);
    const [expandedRows, setExpandedRows] = useState({});

    const fetchValidation = async () => {
        try {
            setLoading(true);
            const data = await apiService.getValidationResults(id);
            setValidation(data);
        } catch (err) {
            setError('Failed to load validation: ' + err.message);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchValidation();
    }, [id]);

    const handleRunValidation = async () => {
        try {
            setValidating(true);
            await apiService.startValidation(id);
            await fetchValidation();
        } catch (err) {
            alert('Validation failed: ' + (err.response?.data?.error || err.message));
        } finally {
            setValidating(false);
        }
    };

    const toggleRow = (idx) => {
        setExpandedRows(prev => ({ ...prev, [idx]: !prev[idx] }));
    };

    if (loading) {
        return (
            <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 400 }}>
                <CircularProgress />
            </Box>
        );
    }

    if (error) {
        return (
            <Box>
                <Alert severity="error">{error}</Alert>
                <Button sx={{ mt: 2 }} onClick={() => navigate('/validations')}>
                    Back to Validations
                </Button>
            </Box>
        );
    }

    if (!validation) return null;

    // Gather all issues across agents for the overview
    const schemaIssues = validation.schema_results?.issues || [];
    const semanticResults = validation.semantic_results?.results || [];
    const semanticInvalid = semanticResults.filter(r => !r.is_valid);
    const repairs = validation.repair_results?.repairs || [];
    const repairsByType = validation.repair_results?.repairs_by_type || {};
    const qualityData = validation.quality_results || {};
    const alerts = validation.alerts || [];
    const isPendingOrFailed = validation.status === 'pending' || validation.status === 'failed';

    // Build combined issue list for overview
    const allIssues = [];
    schemaIssues.forEach(i => allIssues.push({ ...i, agent: 'Schema' }));
    semanticInvalid.forEach(r => {
        (r.issues || []).forEach(i => allIssues.push({
            severity: i.severity,
            message: i.explanation,
            column: i.field,
            type: i.issue_type,
            agent: 'Semantic',
            recommended_action: i.suggested_action,
        }));
    });
    repairs.slice(0, 20).forEach(r => allIssues.push({
        severity: 'medium',
        message: `${r.repair_type}: "${r.column}" repaired (${r.original_value} → ${r.repaired_value})`,
        column: r.column,
        type: r.repair_type,
        agent: 'Repair',
        recommended_action: r.reasoning,
    }));

    // Count by severity
    const severityCounts = { critical: 0, high: 0, medium: 0, low: 0 };
    allIssues.forEach(i => {
        const sev = (i.severity || 'low').toLowerCase();
        if (severityCounts[sev] !== undefined) severityCounts[sev]++;
    });
    // Also count from alerts
    alerts.forEach(a => {
        const sev = (a.severity || 'low').toLowerCase();
        if (severityCounts[sev] !== undefined) severityCounts[sev]++;
    });

    return (
        <Box>
            <Button startIcon={<ArrowBack />} onClick={() => navigate('/validations')} sx={{ mb: 2 }}>
                Back to Validations
            </Button>

            {/* Header */}
            <Paper sx={{ p: 3, mb: 3 }} elevation={2}>
                <Grid container spacing={2} alignItems="center">
                    <Grid item xs={12} md={6}>
                        <Typography variant="h4" gutterBottom sx={{ fontWeight: 600 }}>
                            {validation.dataset_name}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                            ID: {validation.id}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                            Created {validation.created_at
                                ? formatDistanceToNow(new Date(validation.created_at), { addSuffix: true })
                                : '—'}
                        </Typography>
                    </Grid>
                    <Grid item xs={12} md={6}>
                        <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, flexWrap: 'wrap', alignItems: 'center' }}>
                            {/* Run/Retry button for pending or failed */}
                            {isPendingOrFailed && (
                                <Button
                                    variant="contained"
                                    color={validation.status === 'failed' ? 'warning' : 'primary'}
                                    startIcon={validating ? <CircularProgress size={18} color="inherit" /> : (validation.status === 'failed' ? <Replay /> : <PlayArrow />)}
                                    onClick={handleRunValidation}
                                    disabled={validating}
                                    sx={{ fontWeight: 600 }}
                                >
                                    {validating ? 'Validating...' : validation.status === 'failed' ? 'Retry Validation' : 'Run Validation'}
                                </Button>
                            )}
                            <Card sx={{ minWidth: 120 }}>
                                <CardContent sx={{ textAlign: 'center', p: 2, '&:last-child': { pb: 2 } }}>
                                    <Typography variant="h5" sx={{ fontWeight: 700 }}>
                                        {validation.total_records?.toLocaleString()}
                                    </Typography>
                                    <Typography variant="body2" color="text.secondary">Records</Typography>
                                </CardContent>
                            </Card>
                            <Card sx={{ minWidth: 120 }}>
                                <CardContent sx={{ textAlign: 'center', p: 2, '&:last-child': { pb: 2 } }}>
                                    <Chip
                                        label={validation.status}
                                        color={
                                            validation.status === 'completed' ? 'success' :
                                                validation.status === 'failed' ? 'error' :
                                                    validation.status === 'running' ? 'info' : 'warning'
                                        }
                                        sx={{ textTransform: 'capitalize', fontWeight: 600 }}
                                    />
                                </CardContent>
                            </Card>
                            {validation.quality_score != null && (
                                <Card sx={{ minWidth: 120 }}>
                                    <CardContent sx={{ textAlign: 'center', p: 2, '&:last-child': { pb: 2 } }}>
                                        <Typography variant="h5" sx={{
                                            fontWeight: 700,
                                            color: getScoreColor(validation.quality_score)
                                        }}>
                                            {validation.quality_score.toFixed(1)}
                                        </Typography>
                                        <Typography variant="body2" color="text.secondary">Quality Score</Typography>
                                    </CardContent>
                                </Card>
                            )}
                        </Box>
                    </Grid>
                </Grid>
            </Paper>

            {/* Validating progress */}
            {validating && (
                <Paper sx={{ p: 3, mb: 3 }} elevation={2}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                        <CircularProgress size={24} />
                        <Typography variant="h6">Running Validation Pipeline...</Typography>
                    </Box>
                    <LinearProgress />
                    <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                        Processing through Schema Guardian → Drift Detector → Semantic Validator → Auto-Repair → Quality Scorer
                    </Typography>
                </Paper>
            )}

            {/* Agent Results Tabs */}
            {validation.status === 'completed' && (
                <Paper elevation={2}>
                    <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)} variant="scrollable" scrollButtons="auto">
                        <Tab icon={<Speed />} label="Overview" />
                        <Tab icon={<Security />} label="Schema" />
                        <Tab icon={<TrendingUp />} label="Drift" />
                        <Tab icon={<AutoAwesome />} label="Semantic" />
                        <Tab icon={<Build />} label="Repair" />
                        <Tab icon={<Assessment />} label="Quality" />
                    </Tabs>

                    <Box sx={{ p: 3 }}>
                        {/* ===== Overview Tab ===== */}
                        <TabPanel value={tabValue} index={0}>
                            <Typography variant="h6" gutterBottom>Validation Summary</Typography>

                            <Grid container spacing={2} sx={{ mb: 3 }}>
                                {['critical', 'high', 'medium', 'low'].map((severity) => (
                                    <Grid item xs={12} sm={3} key={severity}>
                                        <Card>
                                            <CardContent>
                                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                    {severityIcons[severity]}
                                                    <Typography variant="body2" sx={{ textTransform: 'capitalize' }}>
                                                        {severity}
                                                    </Typography>
                                                </Box>
                                                <Typography variant="h4" sx={{ mt: 1 }}>
                                                    {severityCounts[severity]}
                                                </Typography>
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                ))}
                            </Grid>

                            {/* Agents run summary */}
                            <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>Agents Completed</Typography>
                            <Grid container spacing={2} sx={{ mb: 3 }}>
                                {[
                                    { key: 'schema_results', label: 'Schema Guardian', icon: <Security />, color: '#1976d2' },
                                    { key: 'drift_results', label: 'Drift Detector', icon: <TrendingUp />, color: '#2e7d32' },
                                    { key: 'semantic_results', label: 'Semantic Validator', icon: <AutoAwesome />, color: '#9c27b0' },
                                    { key: 'repair_results', label: 'Auto-Repair', icon: <Build />, color: '#ed6c02' },
                                    { key: 'quality_results', label: 'Quality Scorer', icon: <Assessment />, color: '#d32f2f' },
                                ].map(agent => {
                                    const hasData = validation[agent.key] && Object.keys(validation[agent.key]).length > 0 && !validation[agent.key].error;
                                    return (
                                        <Grid item xs={12} sm={6} md={2.4} key={agent.key}>
                                            <Card sx={{ opacity: hasData ? 1 : 0.5, border: hasData ? `2px solid ${agent.color}` : '2px solid transparent' }}>
                                                <CardContent sx={{ textAlign: 'center', p: 2 }}>
                                                    <Box sx={{ color: agent.color, mb: 1 }}>{agent.icon}</Box>
                                                    <Typography variant="body2" sx={{ fontWeight: 600 }}>{agent.label}</Typography>
                                                    <Chip
                                                        label={hasData ? 'Completed' : 'Skipped'}
                                                        size="small"
                                                        color={hasData ? 'success' : 'default'}
                                                        sx={{ mt: 1 }}
                                                    />
                                                </CardContent>
                                            </Card>
                                        </Grid>
                                    );
                                })}
                            </Grid>

                            {/* Issues list */}
                            <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
                                All Issues ({allIssues.length})
                            </Typography>
                            {allIssues.length === 0 ? (
                                <Alert severity="success" icon={<CheckCircle />}>
                                    No issues detected! Your data passed all validation checks.
                                </Alert>
                            ) : (
                                <List>
                                    {allIssues.slice(0, 25).map((issue, idx) => (
                                        <ListItem key={idx} divider>
                                            <ListItemIcon sx={{ minWidth: 36 }}>
                                                {severityIcons[issue.severity] || severityIcons.low}
                                            </ListItemIcon>
                                            <ListItemText
                                                primary={
                                                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                        <Chip label={issue.agent} size="small" variant="outlined" />
                                                        <Typography variant="body2">{issue.message}</Typography>
                                                    </Box>
                                                }
                                                secondary={issue.recommended_action}
                                            />
                                        </ListItem>
                                    ))}
                                    {allIssues.length > 25 && (
                                        <ListItem>
                                            <ListItemText
                                                primary={<Typography variant="body2" color="text.secondary">
                                                    ...and {allIssues.length - 25} more issues. Check individual tabs for details.
                                                </Typography>}
                                            />
                                        </ListItem>
                                    )}
                                </List>
                            )}
                        </TabPanel>

                        {/* ===== Schema Tab ===== */}
                        <TabPanel value={tabValue} index={1}>
                            <Typography variant="h6" gutterBottom>Schema Validation Results</Typography>

                            {/* Schema overview stats */}
                            {validation.schema_results?.passed !== undefined && (
                                <Alert severity={validation.schema_results.passed ? 'success' : 'warning'} sx={{ mb: 3 }}>
                                    Schema validation {validation.schema_results.passed ? 'passed' : 'found issues'} —
                                    {' '}{validation.schema_results.total_issues || 0} issue(s) detected
                                </Alert>
                            )}

                            {/* Issues list */}
                            {schemaIssues.length > 0 && (
                                <>
                                    <Typography variant="subtitle1" gutterBottom sx={{ mt: 2, fontWeight: 600 }}>
                                        Issues Found
                                    </Typography>
                                    <List>
                                        {schemaIssues.map((issue, idx) => (
                                            <ListItem key={idx} divider>
                                                <ListItemIcon sx={{ minWidth: 36 }}>
                                                    {severityIcons[issue.severity] || severityIcons.low}
                                                </ListItemIcon>
                                                <ListItemText
                                                    primary={
                                                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                            <Chip label={issue.severity} color={severityColors[issue.severity]} size="small" />
                                                            <Typography variant="body1">{issue.message}</Typography>
                                                        </Box>
                                                    }
                                                    secondary={
                                                        <>
                                                            <Typography variant="body2" color="text.secondary">
                                                                Type: {issue.type} {issue.column && `• Column: ${issue.column}`}
                                                            </Typography>
                                                            <Typography variant="body2" sx={{ mt: 0.5, fontStyle: 'italic' }}>
                                                                💡 {issue.recommended_action}
                                                            </Typography>
                                                        </>
                                                    }
                                                />
                                            </ListItem>
                                        ))}
                                    </List>
                                </>
                            )}

                            {/* Detected schema table */}
                            {validation.schema_results?.schema?.columns && (
                                <>
                                    <Typography variant="subtitle1" gutterBottom sx={{ mt: 3, fontWeight: 600 }}>
                                        <DataObject sx={{ verticalAlign: 'middle', mr: 1 }} />
                                        Detected Schema ({Object.keys(validation.schema_results.schema.columns).length} columns)
                                    </Typography>
                                    <TableContainer component={Paper} variant="outlined">
                                        <Table size="small">
                                            <TableHead>
                                                <TableRow sx={{ bgcolor: 'grey.50' }}>
                                                    <TableCell sx={{ fontWeight: 600 }}>Column</TableCell>
                                                    <TableCell sx={{ fontWeight: 600 }}>Type</TableCell>
                                                    <TableCell sx={{ fontWeight: 600 }}>Nullable</TableCell>
                                                    <TableCell sx={{ fontWeight: 600 }}>Null %</TableCell>
                                                    <TableCell sx={{ fontWeight: 600 }}>Unique</TableCell>
                                                    <TableCell sx={{ fontWeight: 600 }}>Stats</TableCell>
                                                </TableRow>
                                            </TableHead>
                                            <TableBody>
                                                {Object.entries(validation.schema_results.schema.columns).map(([col, info]) => (
                                                    <TableRow key={col} hover>
                                                        <TableCell sx={{ fontWeight: 500 }}>{col}</TableCell>
                                                        <TableCell>
                                                            <Chip label={info.dtype} size="small" variant="outlined" />
                                                        </TableCell>
                                                        <TableCell>
                                                            {info.nullable ? (
                                                                <Chip label="Yes" size="small" color="warning" variant="outlined" />
                                                            ) : (
                                                                <Chip label="No" size="small" color="success" variant="outlined" />
                                                            )}
                                                        </TableCell>
                                                        <TableCell>{info.null_percentage?.toFixed(1)}%</TableCell>
                                                        <TableCell>{info.unique_count}</TableCell>
                                                        <TableCell>
                                                            {info.mean !== undefined && (
                                                                <Typography variant="caption">
                                                                    μ={info.mean?.toFixed(2)}, σ={info.std?.toFixed(2)}, [{info.min?.toFixed(1)}–{info.max?.toFixed(1)}]
                                                                </Typography>
                                                            )}
                                                            {info.avg_length !== undefined && (
                                                                <Typography variant="caption">
                                                                    avg len: {info.avg_length?.toFixed(0)}, [{info.min_length}–{info.max_length}]
                                                                </Typography>
                                                            )}
                                                        </TableCell>
                                                    </TableRow>
                                                ))}
                                            </TableBody>
                                        </Table>
                                    </TableContainer>
                                </>
                            )}

                            {/* ─── Column Analytics Charts ─── */}
                            {validation.schema_results?.schema?.columns && (
                                <Box sx={{ mt: 4 }}>
                                    <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
                                        📊 Column Analytics
                                    </Typography>
                                    <Grid container spacing={3}>
                                        <Grid item xs={12} md={6}>
                                            <Paper variant="outlined" sx={{ p: 2 }}>
                                                <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Column Value Ranges (Min / Mean / Max)</Typography>
                                                <ColumnStatsChart columns={validation.schema_results.schema.columns} />
                                            </Paper>
                                        </Grid>
                                        <Grid item xs={12} md={6}>
                                            <Paper variant="outlined" sx={{ p: 2 }}>
                                                <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Data Completeness</Typography>
                                                <NullPercentageChart columns={validation.schema_results.schema.columns} />
                                            </Paper>
                                        </Grid>
                                        <Grid item xs={12} md={6}>
                                            <Paper variant="outlined" sx={{ p: 2 }}>
                                                <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Unique Values per Column</Typography>
                                                <UniqueValuesChart columns={validation.schema_results.schema.columns} />
                                            </Paper>
                                        </Grid>
                                        <Grid item xs={12} md={6}>
                                            <Paper variant="outlined" sx={{ p: 2 }}>
                                                <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Data Type Distribution</Typography>
                                                <DataTypePie columns={validation.schema_results.schema.columns} />
                                            </Paper>
                                        </Grid>
                                    </Grid>
                                </Box>
                            )}
                        </TabPanel>

                        {/* ===== Drift Tab ===== */}
                        <TabPanel value={tabValue} index={2}>
                            <Typography variant="h6" gutterBottom>Drift Detection Results</Typography>
                            {validation.drift_results?.alerts?.length > 0 ? (
                                <>
                                    <Alert severity="warning" sx={{ mb: 2 }}>
                                        Detected {validation.drift_results.total_alerts} drift alerts
                                    </Alert>
                                    <List>
                                        {validation.drift_results.alerts.map((alert, idx) => (
                                            <ListItem key={idx} divider>
                                                <ListItemIcon sx={{ minWidth: 36 }}>
                                                    {severityIcons[alert.severity] || severityIcons.medium}
                                                </ListItemIcon>
                                                <ListItemText
                                                    primary={
                                                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                            <Chip label={alert.severity} color={severityColors[alert.severity]} size="small" />
                                                            <Typography variant="body1">
                                                                {alert.drift_type} detected in column "{alert.column}"
                                                            </Typography>
                                                        </Box>
                                                    }
                                                    secondary={
                                                        <>
                                                            <Typography variant="body2" color="text.secondary">
                                                                {JSON.stringify(alert.details)}
                                                            </Typography>
                                                            <Typography variant="body2" sx={{ mt: 0.5, fontStyle: 'italic' }}>
                                                                💡 {alert.recommended_action}
                                                            </Typography>
                                                        </>
                                                    }
                                                />
                                            </ListItem>
                                        ))}
                                    </List>
                                </>
                            ) : (
                                <Alert severity="info" icon={<Info />}>
                                    {validation.is_baseline
                                        ? 'This dataset has been marked as the BASELINE for its schema. Future uploads with the same structure will be compared against this.'
                                        : Object.keys(validation.drift_results || {}).length === 0
                                            ? 'Drift detection was skipped (no baseline found for this schema).'
                                            : 'No drift detected! Data distribution is stable compared to baseline.'}
                                </Alert>
                            )}
                        </TabPanel>

                        {/* ===== Semantic Tab ===== */}
                        <TabPanel value={tabValue} index={3}>
                            <Typography variant="h6" gutterBottom>Semantic Validation Results</Typography>
                            {validation.semantic_results?.summary ? (
                                <Box>
                                    <Grid container spacing={2} sx={{ mb: 3 }}>
                                        <Grid item xs={6} sm={3}>
                                            <Card>
                                                <CardContent>
                                                    <Typography variant="body2" color="text.secondary">Total Validated</Typography>
                                                    <Typography variant="h5">{validation.semantic_results.validated_records}</Typography>
                                                </CardContent>
                                            </Card>
                                        </Grid>
                                        <Grid item xs={6} sm={3}>
                                            <Card>
                                                <CardContent>
                                                    <Typography variant="body2" color="text.secondary">Valid Records</Typography>
                                                    <Typography variant="h5" sx={{ color: '#2e7d32' }}>
                                                        {validation.semantic_results.summary.valid_records}
                                                    </Typography>
                                                </CardContent>
                                            </Card>
                                        </Grid>
                                        <Grid item xs={6} sm={3}>
                                            <Card>
                                                <CardContent>
                                                    <Typography variant="body2" color="text.secondary">Invalid Records</Typography>
                                                    <Typography variant="h5" color="error">
                                                        {validation.semantic_results.summary.invalid_records}
                                                    </Typography>
                                                </CardContent>
                                            </Card>
                                        </Grid>
                                        <Grid item xs={6} sm={3}>
                                            <Card>
                                                <CardContent>
                                                    <Typography variant="body2" color="text.secondary">Avg Confidence</Typography>
                                                    <Typography variant="h5">
                                                        {(validation.semantic_results.summary.avg_confidence * 100).toFixed(0)}%
                                                    </Typography>
                                                </CardContent>
                                            </Card>
                                        </Grid>
                                    </Grid>

                                    {/* Semantic validation chart */}
                                    <Paper variant="outlined" sx={{ p: 2, mb: 3 }}>
                                        <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Validation Results Distribution</Typography>
                                        <SemanticPieChart summary={validation.semantic_results.summary} />
                                    </Paper>

                                    {validation.semantic_results.error_rate > 0 && (
                                        <Alert severity="warning" sx={{ mb: 2 }}>
                                            Error rate: {(validation.semantic_results.error_rate * 100).toFixed(1)}%
                                            ({validation.semantic_results.high_confidence_issues} high-confidence issues)
                                        </Alert>
                                    )}

                                    {/* Per-record results */}
                                    {semanticResults.length > 0 && (
                                        <>
                                            <Typography variant="subtitle1" gutterBottom sx={{ mt: 2, fontWeight: 600 }}>
                                                Record-Level Results (sampled {semanticResults.length} records)
                                            </Typography>
                                            <TableContainer component={Paper} variant="outlined">
                                                <Table size="small">
                                                    <TableHead>
                                                        <TableRow sx={{ bgcolor: 'grey.50' }}>
                                                            <TableCell sx={{ fontWeight: 600 }}>Record ID</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Status</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Confidence</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Issues</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Details</TableCell>
                                                        </TableRow>
                                                    </TableHead>
                                                    <TableBody>
                                                        {semanticResults.slice(0, 50).map((rec, idx) => (
                                                            <>
                                                                <TableRow key={idx} hover sx={{ bgcolor: rec.is_valid ? 'inherit' : 'rgba(211,47,47,0.04)' }}>
                                                                    <TableCell>{rec.record_id}</TableCell>
                                                                    <TableCell>
                                                                        <Chip
                                                                            label={rec.is_valid ? 'Valid' : 'Invalid'}
                                                                            size="small"
                                                                            color={rec.is_valid ? 'success' : 'error'}
                                                                        />
                                                                    </TableCell>
                                                                    <TableCell>{(rec.overall_confidence * 100).toFixed(0)}%</TableCell>
                                                                    <TableCell>{rec.issues?.length || 0}</TableCell>
                                                                    <TableCell>
                                                                        {rec.issues?.length > 0 && (
                                                                            <IconButton size="small" onClick={() => toggleRow(idx)}>
                                                                                {expandedRows[idx] ? <ExpandLess /> : <ExpandMore />}
                                                                            </IconButton>
                                                                        )}
                                                                    </TableCell>
                                                                </TableRow>
                                                                {expandedRows[idx] && rec.issues?.map((issue, iIdx) => (
                                                                    <TableRow key={`${idx}-${iIdx}`} sx={{ bgcolor: 'grey.50' }}>
                                                                        <TableCell colSpan={5} sx={{ pl: 6 }}>
                                                                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                                                {severityIcons[issue.severity]}
                                                                                <Typography variant="body2">
                                                                                    <strong>{issue.field}</strong>: {issue.explanation}
                                                                                </Typography>
                                                                                <Chip label={issue.issue_type} size="small" variant="outlined" sx={{ ml: 1 }} />
                                                                            </Box>
                                                                            <Typography variant="caption" color="text.secondary" sx={{ pl: 3 }}>
                                                                                💡 {issue.suggested_action}
                                                                            </Typography>
                                                                        </TableCell>
                                                                    </TableRow>
                                                                ))}
                                                            </>
                                                        ))}
                                                    </TableBody>
                                                </Table>
                                            </TableContainer>
                                        </>
                                    )}
                                </Box>
                            ) : (
                                <Alert severity="info">Semantic validation results not available</Alert>
                            )}
                        </TabPanel>

                        {/* ===== Repair Tab ===== */}
                        <TabPanel value={tabValue} index={4}>
                            <Typography variant="h6" gutterBottom>Auto-Repair Results</Typography>
                            {validation.repair_results?.total_repairs > 0 ? (
                                <Box>
                                    <Alert severity="info" sx={{ mb: 2 }} icon={<Build />}>
                                        Applied {validation.repair_results.total_repairs} automatic repairs across the dataset
                                    </Alert>

                                    <Box sx={{ mb: 3 }}>
                                        <Button
                                            variant="contained"
                                            color="secondary"
                                            startIcon={<Build />}
                                            href={`http://localhost:5000/api/download/${validation.id}/repaired`}
                                            target="_blank"
                                        >
                                            Download Repaired Dataset
                                        </Button>
                                    </Box>

                                    {/* Repairs by type breakdown */}
                                    <Typography variant="subtitle1" gutterBottom sx={{ mt: 2, fontWeight: 600 }}>
                                        Repairs by Type
                                    </Typography>
                                    <Grid container spacing={2} sx={{ mb: 3 }}>
                                        {Object.entries(repairsByType).map(([type, count]) => (
                                            <Grid item xs={6} sm={4} md={3} key={type}>
                                                <Card variant="outlined">
                                                    <CardContent sx={{ textAlign: 'center' }}>
                                                        <Typography variant="h5" sx={{ fontWeight: 700, color: '#ed6c02' }}>
                                                            {count}
                                                        </Typography>
                                                        <Typography variant="body2" color="text.secondary">
                                                            {type.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                                                        </Typography>
                                                    </CardContent>
                                                </Card>
                                            </Grid>
                                        ))}
                                    </Grid>

                                    {/* Repairs chart */}
                                    {Object.keys(repairsByType).length > 0 && (
                                        <Paper variant="outlined" sx={{ p: 2, mb: 3 }}>
                                            <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Repairs by Type</Typography>
                                            <RepairsByTypePie repairsByType={repairsByType} />
                                        </Paper>
                                    )}

                                    {/* Individual repairs table */}
                                    {repairs.length > 0 && (
                                        <>
                                            <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
                                                <SwapHoriz sx={{ verticalAlign: 'middle', mr: 1 }} />
                                                Individual Repairs ({repairs.length})
                                            </Typography>
                                            <TableContainer component={Paper} variant="outlined">
                                                <Table size="small">
                                                    <TableHead>
                                                        <TableRow sx={{ bgcolor: 'grey.50' }}>
                                                            <TableCell sx={{ fontWeight: 600 }}>Column</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Type</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Original</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Repaired</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Confidence</TableCell>
                                                            <TableCell sx={{ fontWeight: 600 }}>Reasoning</TableCell>
                                                        </TableRow>
                                                    </TableHead>
                                                    <TableBody>
                                                        {repairs.slice(0, 100).map((repair, idx) => (
                                                            <TableRow key={idx} hover>
                                                                <TableCell sx={{ fontWeight: 500 }}>{repair.column}</TableCell>
                                                                <TableCell>
                                                                    <Chip label={repair.repair_type?.replace(/_/g, ' ')} size="small" variant="outlined" />
                                                                </TableCell>
                                                                <TableCell>
                                                                    <Typography variant="body2" sx={{ color: '#d32f2f', textDecoration: 'line-through' }}>
                                                                        {String(repair.original_value)}
                                                                    </Typography>
                                                                </TableCell>
                                                                <TableCell>
                                                                    <Typography variant="body2" sx={{ color: '#2e7d32', fontWeight: 600 }}>
                                                                        {String(repair.repaired_value)}
                                                                    </Typography>
                                                                </TableCell>
                                                                <TableCell>
                                                                    <Chip
                                                                        label={`${(repair.confidence * 100).toFixed(0)}%`}
                                                                        size="small"
                                                                        color={repair.confidence >= 0.8 ? 'success' : repair.confidence >= 0.5 ? 'warning' : 'error'}
                                                                    />
                                                                </TableCell>
                                                                <TableCell>
                                                                    <Typography variant="caption" color="text.secondary">
                                                                        {repair.reasoning}
                                                                    </Typography>
                                                                </TableCell>
                                                            </TableRow>
                                                        ))}
                                                    </TableBody>
                                                </Table>
                                            </TableContainer>
                                        </>
                                    )}
                                </Box>
                            ) : (
                                <Alert severity="success" icon={<CheckCircle />}>
                                    No repairs needed! The dataset is clean.
                                </Alert>
                            )}
                        </TabPanel>

                        {/* ===== Quality Tab ===== */}
                        <TabPanel value={tabValue} index={5}>
                            <Typography variant="h6" gutterBottom>Quality Score Breakdown</Typography>
                            {qualityData.overall_score !== undefined ? (
                                <Box>
                                    {/* Overall score */}
                                    <Paper sx={{ p: 3, mb: 3, textAlign: 'center', bgcolor: 'grey.50' }} variant="outlined">
                                        <Typography variant="h2" sx={{ fontWeight: 700, color: getScoreColor(qualityData.overall_score) }}>
                                            {qualityData.overall_score?.toFixed(1)}
                                        </Typography>
                                        <Typography variant="h6" color="text.secondary">
                                            Overall Quality — Grade: {qualityData.grade || '—'}
                                        </Typography>
                                        <LinearProgress
                                            variant="determinate"
                                            value={qualityData.overall_score || 0}
                                            sx={{
                                                height: 12,
                                                borderRadius: 6,
                                                mt: 2,
                                                maxWidth: 400,
                                                mx: 'auto',
                                                bgcolor: 'rgba(0,0,0,0.08)',
                                                '& .MuiLinearProgress-bar': {
                                                    bgcolor: getScoreColor(qualityData.overall_score),
                                                    borderRadius: 6,
                                                },
                                            }}
                                        />
                                    </Paper>

                                    {/* ─── Charts Section ─── */}
                                    <Grid container spacing={3} sx={{ mb: 4 }}>
                                        <Grid item xs={12} md={6}>
                                            <Paper variant="outlined" sx={{ p: 2 }}>
                                                <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Quality Radar</Typography>
                                                <QualityRadarChart dimensions={qualityData.dimensions} />
                                            </Paper>
                                        </Grid>
                                        <Grid item xs={12} md={6}>
                                            <Paper variant="outlined" sx={{ p: 2 }}>
                                                <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Dimension Scores</Typography>
                                                <QualityDimensionsBar dimensions={qualityData.dimensions} />
                                            </Paper>
                                        </Grid>
                                        {qualityData.dimensions?.find(d => d.name === 'Uniqueness')?.details?.total_rows && (
                                            <Grid item xs={12} md={6}>
                                                <Paper variant="outlined" sx={{ p: 2 }}>
                                                    <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>Uniqueness Breakdown</Typography>
                                                    <UniquenessDonut details={qualityData.dimensions.find(d => d.name === 'Uniqueness').details} />
                                                </Paper>
                                            </Grid>
                                        )}
                                    </Grid>

                                    {/* 6-dimension breakdown cards */}
                                    <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
                                        Quality Dimensions
                                    </Typography>
                                    <Grid container spacing={2} sx={{ mb: 3 }}>
                                        {(qualityData.dimensions || []).map(dim => (
                                            <Grid item xs={6} sm={4} md={2} key={dim.name}>
                                                <QualityGauge
                                                    label={dim.name}
                                                    score={dim.score}
                                                    color={getScoreColor(dim.score || 0)}
                                                />
                                            </Grid>
                                        ))}
                                    </Grid>

                                    {/* Recommendations */}
                                    {qualityData.recommendations?.length > 0 && (
                                        <>
                                            <Typography variant="subtitle1" gutterBottom sx={{ mt: 3, fontWeight: 600 }}>
                                                Recommendations
                                            </Typography>
                                            <List>
                                                {qualityData.recommendations.map((rec, idx) => (
                                                    <ListItem key={idx} divider>
                                                        <ListItemIcon sx={{ minWidth: 36 }}>
                                                            <Info color="primary" />
                                                        </ListItemIcon>
                                                        <ListItemText primary={rec} />
                                                    </ListItem>
                                                ))}
                                            </List>
                                        </>
                                    )}
                                </Box>
                            ) : (
                                <Alert severity="info">Quality scoring results not available</Alert>
                            )}
                        </TabPanel>
                    </Box>
                </Paper>
            )}

            {/* Show message for non-completed states */}
            {validation.status === 'pending' && !validating && (
                <Paper sx={{ p: 4, textAlign: 'center' }} elevation={2}>
                    <Typography variant="h6" color="text.secondary" gutterBottom>
                        Validation has not been run yet
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                        Click "Run Validation" to start the AI quality check pipeline
                    </Typography>
                    <Button variant="contained" startIcon={<PlayArrow />} onClick={handleRunValidation} disabled={validating}>
                        Run Validation Now
                    </Button>
                </Paper>
            )}

            {validation.status === 'failed' && !validating && (
                <Paper sx={{ p: 4, textAlign: 'center' }} elevation={2}>
                    <Alert severity="error" sx={{ mb: 3 }}>
                        Validation failed. You can retry the validation process.
                    </Alert>
                    <Button variant="contained" color="warning" startIcon={<Replay />} onClick={handleRunValidation} disabled={validating}>
                        Retry Validation
                    </Button>
                </Paper>
            )}
        </Box>
    );
}

export default ValidationDetailsPage;
