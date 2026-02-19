import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
    Box,
    Typography,
    Paper,
    Table,
    TableBody,
    TableCell,
    TableContainer,
    TableHead,
    TableRow,
    Chip,
    IconButton,
    Button,
    CircularProgress,
    Alert,
    Tooltip,
} from '@mui/material';
import {
    Visibility,
    Delete,
    Refresh,
    CheckCircle,
    Error,
    HourglassEmpty,
    Cancel,
    PlayArrow,
    Replay,
} from '@mui/icons-material';
import { apiService } from '../services/api';
import { formatDistanceToNow } from 'date-fns';

const statusColors = {
    pending: 'warning',
    running: 'info',
    completed: 'success',
    failed: 'error',
};

const statusIcons = {
    pending: <HourglassEmpty />,
    running: <CircularProgress size={20} />,
    completed: <CheckCircle />,
    failed: <Error />,
};

function ValidationPage() {
    const navigate = useNavigate();
    const [validations, setValidations] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [runningIds, setRunningIds] = useState(new Set());

    const fetchValidations = async () => {
        try {
            setLoading(true);
            setError(null);
            const data = await apiService.listValidations();
            setValidations(data.validations || []);
        } catch (err) {
            setError('Failed to load validations: ' + err.message);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchValidations();
    }, []);

    const handleDelete = async (id, event) => {
        event.stopPropagation();

        if (!confirm('Are you sure you want to delete this validation run?')) {
            return;
        }

        try {
            await apiService.deleteValidation(id);
            fetchValidations();
        } catch (err) {
            alert('Failed to delete: ' + err.message);
        }
    };

    const handleRunValidation = async (id, event) => {
        event.stopPropagation();
        try {
            setRunningIds(prev => new Set([...prev, id]));
            await apiService.startValidation(id);
            await fetchValidations();
        } catch (err) {
            alert('Validation failed: ' + (err.response?.data?.error || err.message));
        } finally {
            setRunningIds(prev => {
                const next = new Set(prev);
                next.delete(id);
                return next;
            });
        }
    };

    const handleViewDetails = (id) => {
        navigate(`/validations/${id}`);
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
                <Alert severity="error" action={
                    <Button color="inherit" size="small" onClick={fetchValidations}>
                        Retry
                    </Button>
                }>
                    {error}
                </Alert>
            </Box>
        );
    }

    return (
        <Box>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
                <Typography variant="h4" sx={{ fontWeight: 600 }}>
                    Validation Runs
                </Typography>
                <Button
                    startIcon={<Refresh />}
                    variant="outlined"
                    onClick={fetchValidations}
                >
                    Refresh
                </Button>
            </Box>

            {validations.length === 0 ? (
                <Paper sx={{ p: 4, textAlign: 'center' }}>
                    <Typography variant="h6" color="text.secondary" gutterBottom>
                        No validation runs yet
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                        Upload a dataset from the home page to get started
                    </Typography>
                    <Button variant="contained" onClick={() => navigate('/')}>
                        Go to Home
                    </Button>
                </Paper>
            ) : (
                <TableContainer component={Paper} elevation={2}>
                    <Table>
                        <TableHead>
                            <TableRow sx={{ bgcolor: 'primary.main' }}>
                                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Dataset</TableCell>
                                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Records</TableCell>
                                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Status</TableCell>
                                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Quality Score</TableCell>
                                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Created</TableCell>
                                <TableCell sx={{ color: 'white', fontWeight: 600 }} align="right">Actions</TableCell>
                            </TableRow>
                        </TableHead>
                        <TableBody>
                            {validations.map((validation) => {
                                const isPendingOrFailed = validation.status === 'pending' || validation.status === 'failed';
                                const isRunning = runningIds.has(validation.id);

                                return (
                                    <TableRow
                                        key={validation.id}
                                        hover
                                        sx={{ cursor: 'pointer', '&:hover': { bgcolor: 'action.hover' } }}
                                        onClick={() => handleViewDetails(validation.id)}
                                    >
                                        <TableCell>
                                            <Typography variant="body1" sx={{ fontWeight: 500 }}>
                                                {validation.dataset_name}
                                            </Typography>
                                        </TableCell>
                                        <TableCell>
                                            <Typography variant="body2">
                                                {validation.total_records?.toLocaleString() || 0}
                                            </Typography>
                                        </TableCell>
                                        <TableCell>
                                            <Chip
                                                icon={isRunning ? <CircularProgress size={16} /> : statusIcons[validation.status]}
                                                label={isRunning ? 'running' : validation.status}
                                                color={isRunning ? 'info' : statusColors[validation.status]}
                                                size="small"
                                                sx={{ textTransform: 'capitalize' }}
                                            />
                                        </TableCell>
                                        <TableCell>
                                            {validation.quality_score !== null && validation.quality_score !== undefined ? (
                                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                                    <Typography
                                                        variant="body2"
                                                        sx={{
                                                            fontWeight: 600,
                                                            color: validation.quality_score >= 75 ? 'success.main' :
                                                                validation.quality_score >= 60 ? 'warning.main' : 'error.main'
                                                        }}
                                                    >
                                                        {validation.quality_score.toFixed(1)}
                                                    </Typography>
                                                    {validation.overall_passed ? (
                                                        <CheckCircle fontSize="small" color="success" />
                                                    ) : (
                                                        <Cancel fontSize="small" color="error" />
                                                    )}
                                                </Box>
                                            ) : (
                                                <Typography variant="body2" color="text.secondary">
                                                    -
                                                </Typography>
                                            )}
                                        </TableCell>
                                        <TableCell>
                                            <Typography variant="body2" color="text.secondary">
                                                {validation.created_at
                                                    ? formatDistanceToNow(new Date(validation.created_at), { addSuffix: true })
                                                    : '-'}
                                            </Typography>
                                        </TableCell>
                                        <TableCell align="right">
                                            {isPendingOrFailed && (
                                                <Tooltip title={validation.status === 'failed' ? 'Retry Validation' : 'Run Validation'}>
                                                    <IconButton
                                                        size="small"
                                                        color="warning"
                                                        onClick={(e) => handleRunValidation(validation.id, e)}
                                                        disabled={isRunning}
                                                    >
                                                        {isRunning ? <CircularProgress size={18} /> : (validation.status === 'failed' ? <Replay /> : <PlayArrow />)}
                                                    </IconButton>
                                                </Tooltip>
                                            )}
                                            <Tooltip title="View Details">
                                                <IconButton
                                                    size="small"
                                                    color="primary"
                                                    onClick={(e) => {
                                                        e.stopPropagation();
                                                        handleViewDetails(validation.id);
                                                    }}
                                                >
                                                    <Visibility />
                                                </IconButton>
                                            </Tooltip>
                                            <Tooltip title="Delete">
                                                <IconButton
                                                    size="small"
                                                    color="error"
                                                    onClick={(e) => handleDelete(validation.id, e)}
                                                >
                                                    <Delete />
                                                </IconButton>
                                            </Tooltip>
                                        </TableCell>
                                    </TableRow>
                                );
                            })}
                        </TableBody>
                    </Table>
                </TableContainer>
            )}
        </Box>
    );
}

export default ValidationPage;

