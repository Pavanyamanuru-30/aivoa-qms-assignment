import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchComplaints } from '../features/complaintsSlice';
import { Box, Typography, Grid, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip, Button, IconButton } from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import RefreshIcon from '@mui/icons-material/Refresh';
import NewComplaintDialog from '../components/NewComplaintDialog';

const Dashboard = () => {
  const dispatch = useDispatch();
  const { items: complaints, isLoading } = useSelector((state) => state.complaints);
  const [openNew, setOpenNew] = useState(false);

  useEffect(() => {
    dispatch(fetchComplaints());
  }, [dispatch]);

  const getSeverityColor = (severity) => {
    switch(severity) {
      case 'Critical': return 'error';
      case 'High': return 'warning';
      case 'Medium': return 'info';
      case 'Low': return 'success';
      default: return 'default';
    }
  };

  const statBoxes = [
    { label: 'Total Complaints', value: complaints.length, color: '#3b82f6' },
    { label: 'Open', value: complaints.filter(c => c.Status === 'Open').length, color: '#f59e0b' },
    { label: 'Critical / High', value: complaints.filter(c => c.Severity === 'Critical' || c.Severity === 'High').length, color: '#ef4444' },
  ];

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
        <Typography variant="h4" fontWeight="bold">
          Dashboard
        </Typography>
        <Box>
          <IconButton onClick={() => dispatch(fetchComplaints())} sx={{ mr: 1 }} color="primary">
            <RefreshIcon />
          </IconButton>
          <Button variant="contained" startIcon={<AddIcon />} onClick={() => setOpenNew(true)}>
            New Complaint
          </Button>
        </Box>
      </Box>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        {statBoxes.map((stat, index) => (
          <Grid item xs={12} md={4} key={index}>
            <Paper elevation={2} sx={{ p: 3, display: 'flex', flexDirection: 'column', borderTop: `4px solid ${stat.color}`, borderRadius: 2 }}>
              <Typography variant="subtitle2" color="text.secondary" fontWeight="bold" textTransform="uppercase">
                {stat.label}
              </Typography>
              <Typography variant="h3" fontWeight="bold" sx={{ mt: 1 }}>
                {stat.value}
              </Typography>
            </Paper>
          </Grid>
        ))}
      </Grid>

      <Paper elevation={2} sx={{ width: '100%', overflow: 'hidden', borderRadius: 2 }}>
        <Box sx={{ p: 2, borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
          <Typography variant="h6" fontWeight="bold">Recent Complaints</Typography>
        </Box>
        <TableContainer sx={{ maxHeight: 440 }}>
          <Table stickyHeader aria-label="sticky table">
            <TableHead>
              <TableRow>
                <TableCell>ID</TableCell>
                <TableCell>Customer</TableCell>
                <TableCell>Product</TableCell>
                <TableCell>Batch</TableCell>
                <TableCell>Severity</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Summary</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {complaints.slice().reverse().map((row) => (
                <TableRow hover role="checkbox" tabIndex={-1} key={row.ComplaintID}>
                  <TableCell>#{row.ComplaintID}</TableCell>
                  <TableCell>{row.CustomerName || 'N/A'}</TableCell>
                  <TableCell>{row.ProductName || 'N/A'}</TableCell>
                  <TableCell>{row.BatchNo || 'N/A'}</TableCell>
                  <TableCell>
                    <Chip label={row.Severity || 'Unknown'} color={getSeverityColor(row.Severity)} size="small" />
                  </TableCell>
                  <TableCell>
                    <Chip label={row.Status} size="small" variant="outlined" />
                  </TableCell>
                  <TableCell sx={{ maxWidth: 250, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    {row.Summary || 'No summary'}
                  </TableCell>
                </TableRow>
              ))}
              {complaints.length === 0 && !isLoading && (
                <TableRow>
                  <TableCell colSpan={7} align="center" sx={{ py: 3 }}>
                    No complaints found.
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      <NewComplaintDialog open={openNew} onClose={() => setOpenNew(false)} />
    </Box>
  );
};

export default Dashboard;
