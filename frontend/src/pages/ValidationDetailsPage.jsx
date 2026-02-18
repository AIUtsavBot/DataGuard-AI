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
} from '@mui/material';
import {
    Security,
    TrendingUp,
    AutoAwesome,
    Build,
    Speed,
    CheckCircle,
    Warning,
    Error,
    Info,
    ArrowBack,
} from '@mui/icons-material';
import { apiService } from '../services/api';
import { formatDistanceToNow } from 'date-fns';

const severityIcons = {
    low: <Info color="info" />,
    medium: <Warning color="warning" />,
    high: <Error color="error" />,
    critical: <Error sx={{ color: '#d32f2f' }} />,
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

function ValidationDetailsPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [validation, setValidation] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [tabValue, setTabValue] = useState(0);

    useEffect(() => {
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

        fetchValidation();
    }, [id]);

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

    if (!validation) {
        return null;
    }

    const alerts = validation.alerts || [];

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
                            Created {formatDistanceToNow(new Date(validation.created_at), { addSuffix: true })}
                        </Typography>
                    </Grid>
                    <Grid item xs={12} md={6}>
                        <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, flexWrap: 'wrap' }}>
                            <Card sx={{ minWidth: 120 }}>
                                <CardContent sx={{ textAlign: 'center', p: 2, '&:last-child': { pb: 2 } }}>
                                    <Typography variant="h5" sx={{ fontWeight: 700 }}>
                                        {validation.total_records?.toLocaleString()}
                                    </Typography>
                                    <Typography variant="body2" color="text.secondary">
                                        Records
                                    </Typography>
                                </CardContent>
                            </Card>
                            <Card sx={{ minWidth: 120 }}>
                                <CardContent sx={{ textAlign: 'center', p: 2, '&:last-child': { pb: 2 } }}>
                                    <Typography variant="h5" sx={{
                                        fontWeight: 700,
                                        color: validation.overall_passed ? 'success.main' : 'error.main'
                                    }}>
                                        {validation.overall_passed ? <CheckCircle /> : <Error />}
                                    </Typography>
                                    <Typography variant="body2" color="text.secondary">
                                        {validation.overall_passed ? 'Passed' : 'Failed'}
                                    </Typography>
                                </CardContent>
                            </Card>
                            {validation.quality_score !== null && (
                                <Card sx={{ minWidth: 120 }}>
                                    <CardContent sx={{ textAlign: 'center', p: 2, '&:last-child': { pb: 2 } }}>
                                        <Typography variant="h5" sx={{
                                            fontWeight: 700,
                                            color: validation.quality_score >= 75 ? 'success.main' :
                                                validation.quality_score >= 60 ? 'warning.main' : 'error.main'
                                        }}>
                                            {validation.quality_score.toFixed(1)}
                                        </Typography>
                                        <Typography variant="body2" color="text.secondary">
                                            Quality Score
                                        </Typography>
                                    </CardContent>
                                </Card>
                            )}
                        </Box>
                    </Grid>
                </Grid>
            </Paper>

            {/* Agent Results Tabs */}
            <Paper elevation={2}>
                <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
                    <Tab icon={<Speed />} label="Overview" />
                    <Tab icon={<Security />} label="Schema" />
                    <Tab icon={<TrendingUp />} label="Drift" />
                    <Tab icon={<AutoAwesome />} label="Semantic" />
                    <Tab icon={<Build />} label="Repair" />
                </Tabs>

                <Box sx={{ p: 3 }}>
                    {/* Overview Tab */}
                    <TabPanel value={tabValue} index={0}>
                        <Typography variant="h6" gutterBottom>Validation Summary</Typography>

                        {/* Alerts by Severity */}
                        <Grid container spacing={2} sx={{ mb: 3 }}>
                            {['critical', 'high', 'medium', 'low'].map((severity) => {
                                const count = alerts.filter(a => a.severity === severity).length;
                                return (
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
                                                    {count}
                                                </Typography>
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                );
                            })}
                        </Grid>

                        {/* Recent Alerts */}
                        <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>Recent Alerts</Typography>
                        {alerts.length === 0 ? (
                            <Alert severity="success">No issues detected!</Alert>
                        ) : (
                            <List>
                                {alerts.slice(0, 10).map((alert, idx) => (
                                    <ListItem key={idx} divider>
                                        <ListItemText
                                            primary={
                                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                    {severityIcons[alert.severity]}
                                                    <Chip label={alert.agent_type} size="small" sx={{ mr: 1 }} />
                                                    {alert.message}
                                                </Box>
                                            }
                                            secondary={alert.recommended_action}
                                        />
                                    </ListItem>
                                ))}
                            </List>
                        )}
                    </TabPanel>

                    {/* Schema Tab */}
                    <TabPanel value={tabValue} index={1}>
                        <Typography variant="h6" gutterBottom>Schema Validation Results</Typography>
                        {validation.schema_results?.issues?.length > 0 ? (
                            <List>
                                {validation.schema_results.issues.map((issue, idx) => (
                                    <ListItem key={idx} divider>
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
                        ) : (
                            <Alert severity="success">Schema validation passed! No issues found.</Alert>
                        )}
                    </TabPanel>

                    {/* Drift Tab */}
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
                            <Alert severity="success">No drift detected! Data distribution is stable.</Alert>
                        )}
                    </TabPanel>

                    {/* Semantic Tab */}
                    <TabPanel value={tabValue} index={3}>
                        <Typography variant="h6" gutterBottom>Semantic Validation Results</Typography>
                        {validation.semantic_results?.summary ? (
                            <Box>
                                <Grid container spacing={2} sx={{ mb: 3 }}>
                                    <Grid item xs={4}>
                                        <Card>
                                            <CardContent>
                                                <Typography variant="body2" color="text.secondary">Valid Records</Typography>
                                                <Typography variant="h5">
                                                    {validation.semantic_results.summary.valid_records}
                                                </Typography>
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                    <Grid item xs={4}>
                                        <Card>
                                            <CardContent>
                                                <Typography variant="body2" color="text.secondary">Invalid Records</Typography>
                                                <Typography variant="h5" color="error">
                                                    {validation.semantic_results.summary.invalid_records}
                                                </Typography>
                                            </CardContent>
                                        </Card>
                                    </Grid>
                                    <Grid item xs={4}>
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
                                {validation.semantic_results.high_confidence_issues > 0 && (
                                    <Alert severity="warning">
                                        Found {validation.semantic_results.high_confidence_issues} high-confidence semantic issues
                                    </Alert>
                                )}
                            </Box>
                        ) : (
                            <Alert severity="info">Semantic validation results not available</Alert>
                        )}
                    </TabPanel>

                    {/* Repair Tab */}
                    <TabPanel value={tabValue} index={4}>
                        <Typography variant="h6" gutterBottom>Auto-Repair Results</Typography>
                        {validation.repair_results?.total_repairs > 0 ? (
                            <Box>
                                <Alert severity="info" sx={{ mb: 2 }}>
                                    Applied {validation.repair_results.total_repairs} automatic repairs
                                </Alert>
                                <Typography variant="body1" gutterBottom>
                                    Repair Summary:
                                </Typography>
                                <List>
                                    {Object.entries(validation.repair_results.repairs_by_type || {}).map(([type, count]) => (
                                        <ListItem key={type}>
                                            <ListItemText
                                                primary={type.replace(/_/g, ' ').toUpperCase()}
                                                secondary={`${count} repairs applied`}
                                            />
                                        </ListItem>
                                    ))}
                                </List>
                            </Box>
                        ) : (
                            <Alert severity="success">No repairs needed!</Alert>
                        )}
                    </TabPanel>
                </Box>
            </Paper>
        </Box>
    );
}

export default ValidationDetailsPage;
