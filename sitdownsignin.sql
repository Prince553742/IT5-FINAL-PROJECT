-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Oct 12, 2025 at 09:02 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `sitdownsignin`
--

-- --------------------------------------------------------

--
-- Table structure for table `emploaccounts`
--

CREATE TABLE `emploaccounts` (
  `employee_id` int(11) NOT NULL,
  `first_name` varchar(20) NOT NULL,
  `last_name` varchar(20) NOT NULL,
  `email` varchar(20) NOT NULL,
  `password` varchar(100) NOT NULL,
  `role` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `emploaccounts`
--

INSERT INTO `emploaccounts` (`employee_id`, `first_name`, `last_name`, `email`, `password`, `role`) VALUES
(1, 'Rhea', 'Tonacao', 'rhea@gmail.com', '$2b$12$Ehv2xgw/eoAboJTDSzVePOErtKglhAnRDzyT92QK.PpMRSnnSEy9q', 'Employee'),
(2, 'Raiven', 'Suralta', 'raiven@gmail.com', '$2b$12$hZiXQ5j3waeKRRMW/BHzhOMO8zn2qUTlgvBuzpr3VxkPVdUDdi/86', 'Employee'),
(3, 'Gabriel', 'Nonato', 'gabriel@gmail.com', '$2b$12$sm5XVV5cgkXj9JfJAh1SvusrWdotmu1aJMMRKHqz7Udi9oFISXTgq', 'Employee'),
(4, 'Jessa', 'Cantila', 'jessa@gmail.com', '$2b$12$OLgKCEB3jxh14vdpwqSq8.FHVdXX5yfNHF.Y03R1H2EUemNbFgiCm', 'HR Manager');

-- --------------------------------------------------------

--
-- Table structure for table `emploattendance`
--

CREATE TABLE `emploattendance` (
  `attendance_id` int(11) NOT NULL,
  `employee_id` int(11) NOT NULL,
  `date` date NOT NULL,
  `time_in` time NOT NULL,
  `time_out` time DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `emploattendance`
--

INSERT INTO `emploattendance` (`attendance_id`, `employee_id`, `date`, `time_in`, `time_out`) VALUES
(1, 1, '2025-10-12', '14:01:43', '14:59:26'),
(2, 2, '2025-10-12', '14:01:53', '14:59:41'),
(3, 3, '2025-10-12', '14:02:05', '14:59:53');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `emploaccounts`
--
ALTER TABLE `emploaccounts`
  ADD PRIMARY KEY (`employee_id`);

--
-- Indexes for table `emploattendance`
--
ALTER TABLE `emploattendance`
  ADD PRIMARY KEY (`attendance_id`),
  ADD KEY `employee_id` (`employee_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `emploaccounts`
--
ALTER TABLE `emploaccounts`
  MODIFY `employee_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `emploattendance`
--
ALTER TABLE `emploattendance`
  MODIFY `attendance_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `emploattendance`
--
ALTER TABLE `emploattendance`
  ADD CONSTRAINT `emploattendance_ibfk_1` FOREIGN KEY (`employee_id`) REFERENCES `emploaccounts` (`employee_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
