import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Box, Typography, Paper, Button } from '@mui/material';
import { CloudUpload } from '@mui/icons-material';
import { apiService } from '../../services/api';

function FileUploadComponent({ onUploadSuccess, onUploadStart, onUploadEnd }) {
    const onDrop = useCallback(
        async (acceptedFiles) => {
            if (acceptedFiles.length === 0) return;

            const file = acceptedFiles[0];

            try {
                if (onUploadStart) onUploadStart();

                const result = await apiService.uploadDataset(file);

                if (onUploadSuccess) {
                    onUploadSuccess(result);
                }
            } catch (error) {
                console.error('Upload failed:', error);
                alert('Upload failed: ' + (error.response?.data?.error || error.message));
            } finally {
                if (onUploadEnd) onUploadEnd();
            }
        },
        [onUploadSuccess, onUploadStart, onUploadEnd]
    );

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'text/csv': ['.csv'],
            'application/json': ['.json'],
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
            'application/vnd.apache.parquet': ['.parquet'],
        },
        multiple: false,
        maxSize: 100 * 1024 * 1024, // 100MB
    });

    return (
        <Paper
            {...getRootProps()}
            sx={{
                p: 4,
                textAlign: 'center',
                cursor: 'pointer',
                border: '2px dashed',
                borderColor: isDragActive ? 'primary.main' : 'rgba(255,255,255,0.3)',
                backgroundColor: isDragActive ? 'rgba(255,255,255,0.1)' : 'rgba(255,255,255,0.05)',
                transition: 'all 0.2s',
                '&:hover': {
                    borderColor: 'rgba(255,255,255,0.5)',
                    backgroundColor: 'rgba(255,255,255,0.1)',
                },
            }}
            elevation={0}
        >
            <input {...getInputProps()} />
            <CloudUpload sx={{ fontSize: 60, color: 'rgba(255,255,255,0.8)', mb: 2 }} />
            <Typography variant="h6" gutterBottom sx={{ color: 'white' }}>
                {isDragActive ? 'Drop your file here' : 'Upload Dataset for Validation'}
            </Typography>
            <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.8)', mb: 2 }}>
                Drag & drop or click to select • CSV, JSON, Excel, Parquet
            </Typography>
            <Button variant="contained" sx={{ mt: 1, bgcolor: 'white', color: 'primary.main', '&:hover': { bgcolor: 'rgba(255,255,255,0.9)' } }}>
                Choose File
            </Button>
        </Paper>
    );
}

export default FileUploadComponent;
