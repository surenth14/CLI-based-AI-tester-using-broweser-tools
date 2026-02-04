import React from 'react';
import '../index.css';
import TicketDashboard from '../components/TicketDashboard';
import CreateTicket from '../components/CreateTicket';
import TicketList from '../components/TicketList';
import InventoryDashboard from '../components/InventoryDashboard';

const Index = () => {
  return (
    <div>
      <h1>Main Dashboard</h1>
      <TicketDashboard />
      <CreateTicket />
      <TicketList />
      <InventoryDashboard />
    </div>
  );
};

export default Index;
