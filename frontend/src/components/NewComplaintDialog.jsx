import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
import { createComplaint } from '../features/complaintsSlice';
import { Dialog, DialogTitle, DialogContent, DialogActions, Button, TextField, Typography, Box, CircularProgress } from '@mui/material';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';

const NewComplaintDialog = ({ open, onClose }) => {
  const [description, setDescription] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const dispatch = useDispatch();

  const handleSubmit = async () => {
    if (!description) return;
    setIsSubmitting(true);
    await dispatch(createComplaint({ Description: description }));
    setIsSubmitting(false);
    setDescription('');
    onClose();
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle sx={{ display: 'flex', alignItems: 'center', gap: 1, fontWeight: 'bold' }}>
        <AutoAwesomeIcon color="primary" /> AI Complaint Intake
      </DialogTitle>
      <DialogContent dividers>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Paste the raw complaint email or text here. The AI will automatically extract the customer name, product, batch, classify the risk, and summarize it.
        </Typography>
        <TextField
          autoFocus
          margin="dense"
          id="description"
          label="Raw Complaint Text"
          type="text"
          fullWidth
          multiline
          rows={8}
          variant="outlined"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          disabled={isSubmitting}
        />
      </DialogContent>
      <DialogActions sx={{ p: 2 }}>
        <Button onClick={onClose} disabled={isSubmitting}>Cancel</Button>
        <Button 
          onClick={handleSubmit} 
          variant="contained" 
          disabled={!description || isSubmitting}
          startIcon={isSubmitting ? <CircularProgress size={20} color="inherit" /> : <AutoAwesomeIcon />}
        >
          {isSubmitting ? 'Processing AI...' : 'Process & Save'}
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default NewComplaintDialog;
