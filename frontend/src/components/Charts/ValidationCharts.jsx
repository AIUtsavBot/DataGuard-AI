import { Box, Typography, Paper, Grid, Card, CardContent } from '@mui/material';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
    PieChart, Pie, Cell, ResponsiveContainer,
    RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
    ScatterChart, Scatter, ZAxis,
    AreaChart, Area,
} from 'recharts';

const COLORS = ['#1976d2', '#2e7d32', '#ed6c02', '#d32f2f', '#9c27b0', '#0288d1', '#f44336'];
const PASTEL = ['#64b5f6', '#81c784', '#ffb74d', '#e57373', '#ba68c8', '#4fc3f7', '#ff8a65'];

/* ─── Quality Radar Chart ─── */
export function QualityRadarChart({ dimensions }) {
    if (!dimensions?.length) return null;
    const data = dimensions.map(d => ({ dimension: d.name, score: d.score, fullMark: 100 }));
    return (
        <ResponsiveContainer width="100%" height={350}>
            <RadarChart data={data} outerRadius="75%">
                <PolarGrid stroke="#e0e0e0" />
                <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 12, fill: '#555' }} />
                <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10 }} />
                <Radar name="Score" dataKey="score" stroke="#1976d2" fill="#1976d2" fillOpacity={0.3} strokeWidth={2} />
                <Tooltip formatter={(v) => `${v.toFixed(1)}/100`} />
            </RadarChart>
        </ResponsiveContainer>
    );
}

/* ─── Quality Dimensions Bar Chart ─── */
export function QualityDimensionsBar({ dimensions }) {
    if (!dimensions?.length) return null;
    const data = dimensions.map(d => ({
        name: d.name,
        score: parseFloat(d.score?.toFixed(1)),
        weight: (d.weight * 100).toFixed(0),
    }));
    return (
        <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v, name) => name === 'weight' ? `${v}%` : `${v}/100`} />
                <Legend />
                <Bar dataKey="score" fill="#1976d2" radius={[6, 6, 0, 0]} name="Score" />
            </BarChart>
        </ResponsiveContainer>
    );
}

/* ─── Column Statistics Bar Chart (mean, std, min, max) ─── */
export function ColumnStatsChart({ columns }) {
    if (!columns) return null;
    const numericCols = Object.entries(columns).filter(([, info]) => info.mean !== undefined);
    if (!numericCols.length) return null;
    const data = numericCols.map(([name, info]) => ({
        name,
        mean: parseFloat(info.mean?.toFixed(2)),
        std: parseFloat(info.std?.toFixed(2)),
        min: parseFloat(info.min?.toFixed(2)),
        max: parseFloat(info.max?.toFixed(2)),
    }));
    return (
        <ResponsiveContainer width="100%" height={320}>
            <BarChart data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="min" fill="#64b5f6" name="Min" radius={[4, 4, 0, 0]} />
                <Bar dataKey="mean" fill="#1976d2" name="Mean" radius={[4, 4, 0, 0]} />
                <Bar dataKey="max" fill="#0d47a1" name="Max" radius={[4, 4, 0, 0]} />
            </BarChart>
        </ResponsiveContainer>
    );
}

/* ─── Null Percentage Horizontal Bar ─── */
export function NullPercentageChart({ columns }) {
    if (!columns) return null;
    const data = Object.entries(columns).map(([name, info]) => ({
        name,
        filled: parseFloat((100 - (info.null_percentage || 0)).toFixed(1)),
        missing: parseFloat((info.null_percentage || 0).toFixed(1)),
    }));
    return (
        <ResponsiveContainer width="100%" height={Math.max(200, data.length * 45)}>
            <BarChart data={data} layout="vertical" margin={{ top: 5, right: 30, left: 60, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} unit="%" />
                <YAxis type="category" dataKey="name" tick={{ fontSize: 11 }} width={80} />
                <Tooltip formatter={(v) => `${v}%`} />
                <Legend />
                <Bar dataKey="filled" stackId="a" fill="#2e7d32" name="Filled %" radius={[0, 0, 0, 0]} />
                <Bar dataKey="missing" stackId="a" fill="#ef5350" name="Missing %" radius={[0, 4, 4, 0]} />
            </BarChart>
        </ResponsiveContainer>
    );
}

/* ─── Unique Values Bar ─── */
export function UniqueValuesChart({ columns }) {
    if (!columns) return null;
    const data = Object.entries(columns).map(([name, info]) => ({
        name,
        unique: info.unique_count || 0,
    }));
    return (
        <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="unique" fill="#9c27b0" radius={[6, 6, 0, 0]} name="Unique Values" />
            </BarChart>
        </ResponsiveContainer>
    );
}

/* ─── Data Type Distribution Pie ─── */
export function DataTypePie({ columns }) {
    if (!columns) return null;
    const typeCounts = {};
    Object.values(columns).forEach(info => {
        const t = info.dtype || 'unknown';
        typeCounts[t] = (typeCounts[t] || 0) + 1;
    });
    const data = Object.entries(typeCounts).map(([name, value]) => ({ name, value }));
    return (
        <ResponsiveContainer width="100%" height={260}>
            <PieChart>
                <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90}
                    label={({ name, value }) => `${name} (${value})`} labelLine>
                    {data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend />
            </PieChart>
        </ResponsiveContainer>
    );
}

/* ─── Semantic Valid/Invalid Pie ─── */
export function SemanticPieChart({ summary }) {
    if (!summary) return null;
    const data = [
        { name: 'Valid', value: summary.valid_records || 0 },
        { name: 'Invalid', value: summary.invalid_records || 0 },
    ].filter(d => d.value > 0);
    if (!data.length) return null;
    return (
        <ResponsiveContainer width="100%" height={260}>
            <PieChart>
                <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={50} outerRadius={90}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}>
                    <Cell fill="#2e7d32" />
                    <Cell fill="#d32f2f" />
                </Pie>
                <Tooltip />
                <Legend />
            </PieChart>
        </ResponsiveContainer>
    );
}

/* ─── Repairs By Type Pie ─── */
export function RepairsByTypePie({ repairsByType }) {
    if (!repairsByType || !Object.keys(repairsByType).length) return null;
    const data = Object.entries(repairsByType).map(([name, value]) => ({
        name: name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()),
        value,
    }));
    return (
        <ResponsiveContainer width="100%" height={260}>
            <PieChart>
                <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90}
                    label={({ name, value }) => `${name}: ${value}`}>
                    {data.map((_, i) => <Cell key={i} fill={PASTEL[i % PASTEL.length]} />)}
                </Pie>
                <Tooltip />
                <Legend />
            </PieChart>
        </ResponsiveContainer>
    );
}

/* ─── Column Value Range Chart (min-max with std dev bands) ─── */
export function ColumnRangeChart({ columns }) {
    if (!columns) return null;
    const numericCols = Object.entries(columns).filter(([, info]) => info.mean !== undefined);
    if (!numericCols.length) return null;
    const data = numericCols.map(([name, info]) => ({
        name,
        range: [info.min, info.max],
        mean: info.mean,
        stdLow: Math.max(info.min, info.mean - info.std),
        stdHigh: Math.min(info.max, info.mean + info.std),
    }));
    return (
        <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="stdLow" fill="transparent" stackId="range" name="" />
                <Bar dataKey="stdHigh" fill="#bbdefb" stackId="range" name="μ ± σ Range" radius={[4, 4, 0, 0]} />
            </BarChart>
        </ResponsiveContainer>
    );
}

/* ─── Uniqueness Donut (total vs dupes for quality) ─── */
export function UniquenessDonut({ details }) {
    if (!details?.total_rows) return null;
    const data = [
        { name: 'Unique Rows', value: details.unique_rows || 0 },
        { name: 'Duplicate Rows', value: details.duplicate_rows || 0 },
    ];
    return (
        <ResponsiveContainer width="100%" height={260}>
            <PieChart>
                <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={55} outerRadius={90}
                    label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(1)}%`}>
                    <Cell fill="#2e7d32" />
                    <Cell fill="#ef5350" />
                </Pie>
                <Tooltip />
                <Legend />
            </PieChart>
        </ResponsiveContainer>
    );
}
