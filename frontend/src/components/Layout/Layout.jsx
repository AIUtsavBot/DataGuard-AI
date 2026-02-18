import { AppBar, Toolbar, Typography, Container, Box, IconButton, Drawer, List, ListItem, ListItemIcon, ListItemText, ListItemButton } from '@mui/material';
import { Dashboard, Assessment, Settings, Menu as MenuIcon } from '@mui/icons-material';
import { useNavigate, useLocation } from 'react-router-dom';
import { useState } from 'react';

const menuItems = [
    { text: 'Dashboard', icon: <Dashboard />, path: '/' },
    { text: 'Validations', icon: <Assessment />, path: '/validations' },
    { text: 'Settings', icon: <Settings />, path: '/settings' },
];

function Layout({ children }) {
    const navigate = useNavigate();
    const location = useLocation();
    const [drawerOpen, setDrawerOpen] = useState(false);

    const toggleDrawer = (open) => (event) => {
        if (event.type === 'keydown' && (event.key === 'Tab' || event.key === 'Shift')) {
            return;
        }
        setDrawerOpen(open);
    };

    return (
        <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
            {/* App Bar */}
            <AppBar position="static" elevation={1}>
                <Toolbar>
                    <IconButton
                        color="inherit"
                        edge="start"
                        onClick={toggleDrawer(true)}
                        sx={{ mr: 2, display: { sm: 'none' } }}
                    >
                        <MenuIcon />
                    </IconButton>

                    <Box sx={{ display: 'flex', alignItems: 'center', flexGrow: 1 }}>
                        <Typography
                            variant="h6"
                            component="div"
                            sx={{
                                fontWeight: 700,
                                background: 'linear-gradient(45deg, #fff 30%, #90caf9 90%)',
                                backgroundClip: 'text',
                                WebkitBackgroundClip: 'text',
                                WebkitTextFillColor: 'transparent',
                            }}
                        >
                            DataGuard AI
                        </Typography>
                        <Typography
                            variant="body2"
                            sx={{ ml: 2, opacity: 0.8, display: { xs: 'none', sm: 'block' } }}
                        >
                            Multi-Agent Data Quality Assurance
                        </Typography>
                    </Box>

                    <Box sx={{ display: { xs: 'none', sm: 'flex' }, gap: 2 }}>
                        {menuItems.map((item) => (
                            <Typography
                                key={item.path}
                                onClick={() => navigate(item.path)}
                                sx={{
                                    cursor: 'pointer',
                                    opacity: location.pathname === item.path ? 1 : 0.7,
                                    fontWeight: location.pathname === item.path ? 600 : 400,
                                    borderBottom: location.pathname === item.path ? '2px solid white' : 'none',
                                    pb: 0.5,
                                    '&:hover': {
                                        opacity: 1,
                                    },
                                }}
                            >
                                {item.text}
                            </Typography>
                        ))}
                    </Box>
                </Toolbar>
            </AppBar>

            {/* Mobile Drawer */}
            <Drawer anchor="left" open={drawerOpen} onClose={toggleDrawer(false)}>
                <Box sx={{ width: 250 }} role="presentation" onClick={toggleDrawer(false)}>
                    <List>
                        {menuItems.map((item) => (
                            <ListItem key={item.path} disablePadding>
                                <ListItemButton
                                    selected={location.pathname === item.path}
                                    onClick={() => navigate(item.path)}
                                >
                                    <ListItemIcon>{item.icon}</ListItemIcon>
                                    <ListItemText primary={item.text} />
                                </ListItemButton>
                            </ListItem>
                        ))}
                    </List>
                </Box>
            </Drawer>

            {/* Main Content */}
            <Container maxWidth="xl" sx={{ flexGrow: 1, py: 4 }}>
                {children}
            </Container>

            {/* Footer */}
            <Box
                component="footer"
                sx={{
                    py: 3,
                    px: 2,
                    mt: 'auto',
                    backgroundColor: (theme) => theme.palette.grey[100],
                    borderTop: '1px solid',
                    borderColor: 'divider',
                }}
            >
                <Container maxWidth="xl">
                    <Typography variant="body2" color="text.secondary" align="center">
                        © 2026 DataGuard AI. Powered by Multi-Agent AI Systems.
                    </Typography>
                </Container>
            </Box>
        </Box>
    );
}

export default Layout;
